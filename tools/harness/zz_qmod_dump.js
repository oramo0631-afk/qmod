// TEST HARNESS ONLY — never ship in the pack. Dumps final recipes and item/fluid tags after all KubeJS changes.
ServerEvents.loaded(event => {
  console.info('[qmod-dump] start')
  const server = event.server
  const JsonOps = Java.loadClass('com.mojang.serialization.JsonOps')
  const Recipe = Java.loadClass('net.minecraft.world.item.crafting.Recipe')
  const JsonObject = Java.loadClass('com.google.gson.JsonObject')
  const JsonArray = Java.loadClass('com.google.gson.JsonArray')
  const BuiltInRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
  const ops = server.registryAccess().createSerializationContext(JsonOps.INSTANCE)

  const recipes = new JsonArray()
  let ok = 0, bad = 0
  function encodeOne(holder) {
    let o = new JsonObject()
    o.addProperty('id', String(holder.id()))
    try {
      let dr = Recipe.CODEC.encodeStart(ops, holder.value())
      let el = dr.result()
      if (el.isPresent()) { o.add('json', el.get()); ok++ } else { o.addProperty('error', String(dr.error().get())); bad++ }
    } catch (e) { o.addProperty('error', String(e)); bad++ }
    return o
  }
  server.recipeManager.getRecipes().forEach(h => {
    recipes.add(encodeOne(h))
    if ((ok + bad) % 5000 == 0) console.info(`[qmod-dump] ${ok + bad} recipes...`)
  })
  const root = new JsonObject()
  root.add('recipes', recipes)
  JsonIO.write('kubejs/exports/qmod_recipes.json', root)

  const dumpTags = (reg, file) => {
    const t = new JsonObject()
    reg.getTags().forEach(pair => {
      const arr = new JsonArray()
      pair.getSecond().forEach(h => arr.add(String(h.unwrapKey().get().location())))
      t.add(String(pair.getFirst().location()), arr)
    })
    JsonIO.write(file, t)
  }
  dumpTags(BuiltInRegistries.ITEM, 'kubejs/exports/qmod_item_tags.json')
  dumpTags(BuiltInRegistries.FLUID, 'kubejs/exports/qmod_fluid_tags.json')
  const items = new JsonArray()
  BuiltInRegistries.ITEM.keySet().forEach(k => items.add(String(k)))
  const io = new JsonObject(); io.add('items', items)
  JsonIO.write('kubejs/exports/qmod_items.json', io)
  console.info(`[qmod-dump] recipes ok=${ok} failed=${bad}`)
  server.halt(false)
})
