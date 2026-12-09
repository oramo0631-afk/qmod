import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import java.nio.file.*;
import java.util.*;

// For each network payload class: if a method is @OnlyIn(CLIENT), remove the annotation from it but put
// @OnlyIn(CLIENT) on every synthetic lambda it references. The handler then exists on a dedicated server
// (so registration links), while the client-only code inside the lambdas is still stripped there.
public class Fix {
  static final String ONLYIN = "Lnet/neoforged/api/distmarker/OnlyIn;";
  public static void main(String[] a) throws Exception {
    for (String f : a) {
      Path p = Paths.get(f);
      ClassNode cn = new ClassNode();
      new ClassReader(Files.readAllBytes(p)).accept(cn, 0);
      Set<String> lambdas = new HashSet<>();
      boolean changed = false;
      for (MethodNode m : cn.methods) {
        if (m.visibleAnnotations == null) continue;
        Iterator<AnnotationNode> it = m.visibleAnnotations.iterator();
        boolean was = false;
        while (it.hasNext()) { if (it.next().desc.equals(ONLYIN)) { it.remove(); was = true; } }
        if (!was) continue;
        changed = true;
        for (AbstractInsnNode in : m.instructions) {
          if (in instanceof InvokeDynamicInsnNode id) {
            for (Object arg : id.bsmArgs) if (arg instanceof Handle h && h.getOwner().equals(cn.name)) lambdas.add(h.getName() + h.getDesc());
          }
        }
      }
      // lambdas can nest: include lambdas referenced from lambdas
      boolean grew = true;
      while (grew) {
        grew = false;
        for (MethodNode m : cn.methods) {
          if (!lambdas.contains(m.name + m.desc)) continue;
          for (AbstractInsnNode in : m.instructions)
            if (in instanceof InvokeDynamicInsnNode id)
              for (Object arg : id.bsmArgs) if (arg instanceof Handle h && h.getOwner().equals(cn.name) && lambdas.add(h.getName() + h.getDesc())) grew = true;
        }
      }
      for (MethodNode m : cn.methods) {
        if (!lambdas.contains(m.name + m.desc)) continue;
        AnnotationNode an = new AnnotationNode(ONLYIN);
        an.values = new ArrayList<>(List.of("value", new String[]{"Lnet/neoforged/api/distmarker/Dist;", "CLIENT"}));
        if (m.visibleAnnotations == null) m.visibleAnnotations = new ArrayList<>();
        m.visibleAnnotations.add(an);
      }
      if (!changed) continue;
      ClassWriter cw = new ClassWriter(0);
      cn.accept(cw);
      Files.write(p, cw.toByteArray());
      System.out.println("fixed " + f + " lambdas=" + lambdas);
    }
  }
}
