#!/usr/bin/env python3
"""Qmod progression reachability check.

Inputs (from a harness server boot):
  <server>/kubejs/exports/qmod_recipes.json, qmod_item_tags.json, qmod_fluid_tags.json, qmod_items.json
  <server>/mods/*.jar (+ nested jar-in-jar) and the vanilla data jar, for loot tables and worldgen.

Model: items/fluids/chemicals are nodes. A recipe fires when every input slot has one reachable option
and its machine (by recipe type) is reachable. Seeds = things you can gather: blocks placed by worldgen
(and their drops), entity/chest/fishing/gameplay/archaeology loot, loot modifiers, water/lava, plus a
small manual list for mechanics that live in code. Output: milestones reachable or blocked, with why.
"""
import json, sys, os, re, zipfile, io, glob, collections

SERVER = sys.argv[1]
EXP = os.path.join(SERVER, 'kubejs/exports')
OUT = sys.argv[2] if len(sys.argv) > 2 else 'report.md'

recipes = json.load(open(os.path.join(EXP, 'qmod_recipes.json')))['recipes']
item_tags = json.load(open(os.path.join(EXP, 'qmod_item_tags.json')))
fluid_tags = json.load(open(os.path.join(EXP, 'qmod_fluid_tags.json')))
ALL_ITEMS = set(json.load(open(os.path.join(EXP, 'qmod_items.json')))['items'])

# ---------- jars: loot + worldgen ----------
def iter_jars():
    paths = glob.glob(os.path.join(SERVER, 'mods/*.jar'))
    paths += glob.glob(os.path.join(SERVER, 'libraries/net/minecraft/server/*/server-*-extra.jar'))
    paths += glob.glob(os.path.join(SERVER, 'libraries/net/neoforged/neoforge/*/neoforge-*-universal.jar'))
    stack = [(p, open(p, 'rb').read()) for p in paths]
    while stack:
        name, data = stack.pop()
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile:
            continue
        yield name, z
        for n in z.namelist():
            if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
                stack.append((name + '!' + n, z.read(n)))

loot = {}            # loot table id -> json
worldgen_names = set()
loot_modifier_items = set()
NAME_RE = re.compile(r'"Name"\s*:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"')
BLOCK_RE = re.compile(r'"(?:block|state|Name)"\s*:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"')
ITEMISH_RE = re.compile(r'"(?:item|name|id)"\s*:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"')
for jname, z in iter_jars():
    for n in z.namelist():
        if not n.endswith('.json') or not n.startswith('data/'):
            continue
        parts = n.split('/')
        if len(parts) < 4:
            continue
        ns, kind = parts[1], parts[2]
        try:
            raw = z.read(n).decode('utf-8', 'replace')
        except Exception:
            continue
        if kind in ('loot_table', 'loot_tables'):
            tid = ns + ':' + '/'.join(parts[3:])[:-5]
            try:
                loot[tid] = json.loads(raw)
            except Exception:
                pass
        elif kind == 'worldgen' or (kind == 'neoforge' and len(parts) > 3 and parts[3] == 'biome_modifier'):
            worldgen_names.update(BLOCK_RE.findall(raw))
        elif kind in ('loot_modifiers',) or (kind == 'neoforge' and len(parts) > 3 and parts[3] == 'loot_modifiers'):
            loot_modifier_items.update(m for m in ITEMISH_RE.findall(raw) if m in ALL_ITEMS)

def expand_tag(t, fluid=False):
    t = t.lstrip('#')
    src = fluid_tags if fluid else item_tags
    return set(src.get(t, []))

def loot_items(tid, seen=None):
    seen = seen or set()
    if tid in seen or tid not in loot:
        return set()
    seen.add(tid)
    out = set()
    def walk(o):
        if isinstance(o, dict):
            typ = o.get('type', '')
            if typ in ('minecraft:item', 'item') and isinstance(o.get('name'), str):
                out.add(o['name'])
            elif typ in ('minecraft:tag', 'tag') and isinstance(o.get('name'), str):
                out.update(expand_tag(o['name']))
            elif typ in ('minecraft:loot_table', 'loot_table'):
                v = o.get('value') or o.get('name')
                if isinstance(v, str):
                    out.update(loot_items(v, seen))
                elif isinstance(v, dict):
                    walk(v)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(loot[tid])
    return out

# ---------- seeds ----------
seeds = set(['fluid:minecraft:water', 'fluid:minecraft:lava', 'fluid:minecraft:milk'])
natural_blocks = {b for b in worldgen_names if b in ALL_ITEMS or ('minecraft:' + b.split(':')[1]) in ALL_ITEMS}
block_loot_edges = []   # (block item, drops)
lucky = {}               # item -> a chest/structure loot table it can come from (not reliable progression)
for tid in loot:
    ns, path = tid.split(':', 1)
    if path.startswith('blocks/'):
        block = ns + ':' + path[len('blocks/'):]
        drops = loot_items(tid)
        if block in worldgen_names:
            seeds.update(drops)
            if block in ALL_ITEMS:
                seeds.add(block)   # silk touch / the block itself
        else:
            block_loot_edges.append((block, drops))
    else:
        its = loot_items(tid)
        if re.match(r'(entities|entity|gameplay|fishing|shearing|equipment|brushing)/', path) and not path.startswith('gameplay/hero_of_the_village'):
            seeds.update(its)
        else:
            for i in its: lucky.setdefault(i, tid)
seeds.update(loot_modifier_items)
seeds.update(b for b in natural_blocks if b in ALL_ITEMS)
# Mechanics that live in code (not recipes or loot): keep this list short and explicit.
MANUAL = {
    # AE2: meteorites (code worldgen) hold the presses and sky stone; certus grows from budding quartz
    'ae2:calculation_processor_press', 'ae2:engineering_processor_press', 'ae2:logic_processor_press',
    'ae2:silicon_press', 'ae2:sky_stone_block', 'ae2:certus_quartz_crystal', 'ae2:flawless_budding_quartz',
    # vanilla mob/interaction mechanics without loot tables
    'minecraft:egg', 'minecraft:wither_skeleton_skull', 'minecraft:dragon_egg', 'minecraft:dragon_breath',
    'minecraft:honeycomb', 'minecraft:honey_bottle', 'minecraft:turtle_scute', 'minecraft:armadillo_scute',
    'minecraft:nether_star', 'minecraft:shulker_shell',
}
seeds.update(i for i in MANUAL if i in ALL_ITEMS)
# Vanilla blocks placed by coded features (no block-state "Name" in their worldgen JSON)
CODED_NATURAL = ['kelp', 'seagrass', 'sea_pickle', 'bamboo', 'vine', 'cocoa_beans', 'chorus_flower', 'chorus_fruit',
    'twisting_vines', 'weeping_vines', 'pointed_dripstone', 'dripstone_block', 'sculk', 'sculk_vein', 'sculk_sensor',
    'sculk_shrieker', 'glow_lichen', 'hanging_roots', 'spore_blossom', 'big_dripleaf', 'small_dripleaf', 'moss_block',
    'moss_carpet', 'azalea', 'flowering_azalea', 'glow_berries', 'tube_coral', 'brain_coral', 'bubble_coral', 'fire_coral',
    'horn_coral', 'tube_coral_block', 'brain_coral_block', 'bubble_coral_block', 'fire_coral_block', 'horn_coral_block',
    'tube_coral_fan', 'brain_coral_fan', 'bubble_coral_fan', 'fire_coral_fan', 'horn_coral_fan', 'mangrove_propagule',
    'nether_wart', 'crimson_fungus', 'warped_fungus', 'shroomlight', 'snow_block', 'ice', 'packed_ice', 'blue_ice',
    'obsidian', 'magma_block', 'end_stone', 'mud', 'clay_ball', 'pumpkin', 'melon_slice', 'sweet_berries', 'sugar_cane']
seeds.update(i for i in ('minecraft:' + b for b in CODED_NATURAL) if i in ALL_ITEMS)

# ---------- machines by recipe type ----------
M = {
 'minecraft:smelting': ['minecraft:furnace'], 'minecraft:blasting': ['minecraft:blast_furnace'],
 'minecraft:smoking': ['minecraft:smoker'], 'minecraft:campfire_cooking': ['minecraft:campfire'],
 'minecraft:stonecutting': ['minecraft:stonecutter'], 'minecraft:smithing_transform': ['minecraft:smithing_table'],
 'minecraft:smithing_trim': ['minecraft:smithing_table'],
 'create:mixing': ['create:mechanical_mixer', 'create:basin'], 'create:compacting': ['create:mechanical_press', 'create:basin'],
 'create:pressing': ['create:mechanical_press'], 'create:crushing': ['create:crushing_wheel'], 'create:milling': ['create:millstone'],
 'create:cutting': ['create:mechanical_saw'], 'create:deploying': ['create:deployer'], 'create:filling': ['create:spout'],
 'create:emptying': ['create:item_drain'], 'create:splashing': ['create:encased_fan'], 'create:haunting': ['create:encased_fan'],
 'create:mechanical_crafting': ['create:mechanical_crafter'], 'create:sandpaper_polishing': ['create:sand_paper'],
 'create:sequenced_assembly': ['create:deployer', 'create:mechanical_press', 'create:spout'],
 'ae2:inscriber': ['ae2:inscriber'], 'ae2:charger': ['ae2:charger'],
}
MEK = {'metallurgic_infusing': 'metallurgic_infuser', 'enriching': 'enrichment_chamber', 'crushing': 'crusher',
 'combining': 'combiner', 'separating': 'electrolytic_separator', 'chemical_infusing': 'chemical_infuser',
 'oxidizing': 'chemical_oxidizer', 'dissolution': 'chemical_dissolution_chamber', 'washing': 'chemical_washer',
 'crystallizing': 'chemical_crystallizer', 'injecting': 'chemical_injection_chamber', 'purifying': 'purification_chamber',
 'compressing': 'osmium_compressor', 'sawing': 'precision_sawmill', 'rotary': 'rotary_condensentrator',
 'centrifuging': 'isotopic_centrifuge', 'activating': 'solar_neutron_activator', 'nucleosynthesizing': 'antiprotonic_nucleosynthesizer',
 'reaction': 'pressurized_reaction_chamber', 'evaporating': 'thermal_evaporation_controller', 'pigment_extracting': 'pigment_extractor',
 'pigment_mixing': 'pigment_mixer', 'painting': 'painting_machine', 'smelting': 'energized_smelter'}
for k, v in MEK.items():
    M['mekanism:' + k] = ['mekanism:' + v]
IE_BLOCK = {'blast_furnace': 'blastbrick', 'coke_oven': 'cokebrick', 'alloy': 'alloybrick', 'arc_furnace': 'heavy_engineering',
 'crusher': 'light_engineering', 'metal_press': 'light_engineering', 'squeezer': 'light_engineering', 'fermenter': 'light_engineering',
 'refinery': 'light_engineering', 'mixer': 'light_engineering', 'bottling_machine': 'light_engineering', 'sawmill': 'light_engineering',
 'cloche': 'cloche', 'excavator': 'heavy_engineering', 'blueprint': 'workbench', 'mineral_mix': 'heavy_engineering'}
for k, v in IE_BLOCK.items():
    M['immersiveengineering:' + k] = ['immersiveengineering:hammer', 'immersiveengineering:' + v]

# ---------- recipe parsing ----------
OUT_KEY = re.compile(r'(result|output|byproduct|secondar|extra_drop|slag)', re.I)
SKIP_KEY = {'type', 'group', 'category', 'pattern', 'show_notification', 'conditions', 'neoforge:conditions',
            'processingTime', 'processing_time', 'time', 'cookingtime', 'experience', 'energy', 'heat_requirement',
            'loops', 'duration', 'per_tick_usage', 'mirrored', 'accept_mirrored'}

def nodes_in(o, fluidish=False):
    """All leaf nodes (options) inside an ingredient subtree."""
    out = set()
    if isinstance(o, str):
        if o.startswith('#'):
            out.update(expand_tag(o, fluidish));
            if fluidish: out = {'fluid:' + x for x in out}
        elif ':' in o:
            out.add(('fluid:' + o) if fluidish else o)
        return out
    if isinstance(o, list):
        for v in o:
            out |= nodes_in(v, fluidish)
        return out
    if not isinstance(o, dict):
        return out
    if 'fluid' in o and isinstance(o['fluid'], str):
        out.add('fluid:' + o['fluid'])
    if 'chemical' in o and isinstance(o['chemical'], str):
        out.add('chem:' + o['chemical'])
    if 'gas' in o and isinstance(o['gas'], str):
        out.add('chem:' + o['gas'])
    if 'tag' in o and isinstance(o['tag'], str):
        t = o['tag']
        is_fluid = fluidish or 'amount' in o and t not in item_tags
        if t in item_tags and not fluidish:
            out.update(item_tags[t])
        elif t in fluid_tags:
            out.update('fluid:' + x for x in fluid_tags[t])
        else:
            out.add('tag?:' + t)
    for key in ('item', 'id'):
        v = o.get(key)
        if isinstance(v, str) and ':' in v:
            if v in ALL_ITEMS:
                out.add(v)
            elif o.get('amount') is not None:
                out.add('fluid:' + v)
            else:
                out.add('chem:' + v)
    for k, v in o.items():
        if k in ('item', 'id', 'tag', 'fluid', 'chemical', 'gas', 'count', 'amount', 'chance', 'components'):
            continue
        if isinstance(v, (dict, list)):
            out |= nodes_in(v, fluidish or 'fluid' in k.lower())
    return out

def parse(rec):
    j = rec.get('json')
    if not isinstance(j, dict):
        return None
    typ = j.get('type', '?')
    slots, outs = [], set()
    def walk_inputs(key, v):
        fl = 'fluid' in key.lower()
        if key in ('ingredients', 'inputs') and isinstance(v, list):
            for e in v:
                s = nodes_in(e, fl)
                if s: slots.append(s)
        elif key == 'key' and isinstance(v, dict):
            for e in v.values():
                s = nodes_in(e, fl)
                if s: slots.append(s)
        elif key == 'sequence' and isinstance(v, list):
            for step in v:
                if isinstance(step, dict):
                    for k2, v2 in step.items():
                        if k2 not in SKIP_KEY and not OUT_KEY.search(k2):
                            walk_inputs(k2, v2)
        else:
            s = nodes_in(v, fl)
            if s: slots.append(s)
    for k, v in j.items():
        if k in SKIP_KEY:
            continue
        if OUT_KEY.search(k):
            outs |= {n for n in nodes_in(v, 'fluid' in k.lower()) if not n.startswith('tag?:')}
        else:
            walk_inputs(k, v)
    # sequenced assembly: the transitional item loops back; don't let it gate itself
    if typ == 'create:sequenced_assembly':
        ti = j.get('transitional_item', {})
        tid = ti.get('id') if isinstance(ti, dict) else None
        slots = [s for s in slots if tid not in s]
    machines = M.get(typ, [])
    return {'id': rec['id'], 'type': typ, 'slots': slots, 'outs': outs, 'machines': machines}

parsed = [p for p in (parse(r) for r in recipes) if p and p['outs']]
# block loot of non-natural blocks: break it, get the drops
for block, drops in block_loot_edges:
    if block in ALL_ITEMS and drops - {block}:
        parsed.append({'id': 'loot:' + block, 'type': 'loot', 'slots': [{block}], 'outs': drops - {block}, 'machines': []})

# ---------- fixed point ----------
unknown_tags = collections.Counter()
def fixed_point(seed_set, banned=frozenset()):
  reach = set(seed_set) - set(banned)
  how = {s: 'gathered' for s in seed_set}
  changed = True
  while changed:
    changed = False
    for p in parsed:
        if p['outs'] <= reach:
            continue
        ok = True
        for sl in p['slots']:
            real = {n for n in sl if not n.startswith('tag?:')}
            if not real:
                for n in sl: unknown_tags[n] += 1
                continue          # unknown tag (likely chemicals): don't block on it
            if not (real & reach):
                ok = False; break
        if ok and all(m in reach for m in p['machines']):
            new = p['outs'] - reach - set(banned)
            for o in new:
                reach.add(o); how[o] = p['id']
            if new: changed = True
  return reach, how
reach, how = fixed_point(seeds)                      # strict: no chest/structure loot
reach_l, how_l = fixed_point(seeds | set(lucky))     # with lucky finds

# ---------- report ----------
MILESTONES = [
 ('Create: andesite alloy', 'create:andesite_alloy'), ('Create: brass ingot', 'create:brass_ingot'),
 ('Create: precision mechanism', 'create:precision_mechanism'), ('IE: engineer\'s hammer', 'immersiveengineering:hammer'),
 ('IE: light engineering block', 'immersiveengineering:light_engineering'), ('IE: steel ingot', 'immersiveengineering:ingot_steel'),
 ('IE: heavy engineering block', 'immersiveengineering:heavy_engineering'), ('Mekanism: metallurgic infuser', 'mekanism:metallurgic_infuser'),
 ('Mekanism: basic control circuit', 'mekanism:basic_control_circuit'), ('Mekanism: steel casing', 'mekanism:steel_casing'),
 ('Mekanism: elite control circuit', 'mekanism:elite_control_circuit'), ('Mekanism: ultimate control circuit', 'mekanism:ultimate_control_circuit'),
 ('AE2: inscriber', 'ae2:inscriber'), ('AE2: logic processor', 'ae2:logic_processor'), ('AE2: engineering processor', 'ae2:engineering_processor'),
 ('AE2: ME controller', 'ae2:controller'), ('SFM: manager', 'sfm:manager'), ('Advanced Peripherals: casing', 'advancedperipherals:peripheral_casing'),
 ('ComputerCraft: computer', 'computercraft:computer_normal'), ('ComputerCraft: turtle', 'computercraft:turtle_normal'),
 ('Big Cannons: cannon mount', 'createbigcannons:cannon_mount'), ('Aeronautics: propeller bearing', 'aeronautics:propeller_bearing'),
 ('Northstar: rocket station', 'northstar:rocket_station'), ('Reborn: basic circuit', 'jurassicreborn:basic_circuit'),
 ('Reborn: incubator', 'jurassicreborn:incubator'), ('Reborn: DNA analyzer', 'jurassicreborn:dna_analyzer'),
 ('Reborn: DNA processor', 'jurassicreborn:dna_processor'), ('Reborn: DNA digitizer', 'jurassicreborn:dna_digitizer'),
 ('Reborn: DNA assembler (hybrids)', 'jurassicreborn:dna_assembler'), ('Reborn: cultivator', 'jurassicreborn:cultivator_white'),
 ('Numismatics: depositor', 'numismatics:brass_depositor'), ('Ars Nouveau: enchanting apparatus', 'ars_nouveau:enchanting_apparatus'),
 ('TaCZ: gun smith table', 'tacz:gun_smith_table'), ('Steam n Rails: track', 'create:track'),
]
by_out = collections.defaultdict(list)
for p in parsed:
    for o in p['outs']:
        by_out[o].append(p)

def why_blocked(item, depth=0, seen=None):
    seen = seen or set()
    if item in seen or depth > 4:
        return []
    seen.add(item)
    lines = []
    cands = by_out.get(item, [])
    if not cands:
        return ['  ' * depth + f'- `{item}`: no recipe or loot makes it']
    for p in cands[:3]:
        miss_m = [m for m in p['machines'] if m not in reach]
        miss_s = [sorted(s)[:3] for s in p['slots'] if not ({n for n in s if not n.startswith('tag?:')} & reach) and any(not n.startswith('tag?:') for n in s)]
        lines.append('  ' * depth + f'- `{p["id"]}` ({p["type"]}) missing: ' + ', '.join([f'machine `{m}`' for m in miss_m] + [' or '.join(f'`{x}`' for x in s) for s in miss_s]))
        for m in miss_m[:2]:
            lines += why_blocked(m, depth + 1, seen)
        for s in miss_s[:2]:
            lines += why_blocked(s[0], depth + 1, seen)
    return lines

rows, details = [], []
for name, item in MILESTONES:
    if item not in ALL_ITEMS:
        rows.append(f'| {name} | `{item}` | not in game (check id) |'); continue
    luck = f' · also in loot `{lucky[item]}`' if item in lucky else ''
    if item in reach:
        rows.append(f'| {name} | `{item}` | reachable (via `{how.get(item)}`){luck} |')
    elif item in reach_l:
        rows.append(f'| {name} | `{item}` | **only via lucky loot** (`{lucky.get(item, how_l.get(item))}`) |')
    else:
        rows.append(f'| {name} | `{item}` | **BLOCKED** |')
        details.append(f'### {name}\n' + '\n'.join(why_blocked(item)))

# ---------- gate leak tests: without the prerequisite, the gated item must be unreachable ----------
LEAKS = [
 ('IE needs Create brass', ['create:brass_ingot'], ['immersiveengineering:hammer', 'immersiveengineering:light_engineering']),
 ('Mekanism needs IE', ['immersiveengineering:hammer'], ['mekanism:metallurgic_infuser', 'mekanism:basic_control_circuit']),
 ('AE2 processors need Mekanism', ['mekanism:metallurgic_infuser'], ['ae2:inscriber', 'ae2:logic_processor', 'ae2:controller']),
 ('Rockets need AE2', ['ae2:inscriber'], ['northstar:rocket_station']),
 ('Cannons + aircraft need Mekanism', ['mekanism:metallurgic_infuser'], ['createbigcannons:cannon_mount', 'createbigcannons:cannon_builder', 'aeronautics:propeller_bearing', 'aeronautics:adjustable_burner']),
 ('SFM + Advanced Peripherals need brass', ['create:brass_ingot'], ['sfm:manager', 'advancedperipherals:peripheral_casing']),
 ('Reborn lab needs Mekanism', ['mekanism:metallurgic_infuser'], ['jurassicreborn:basic_circuit', 'jurassicreborn:incubator', 'jurassicreborn:dna_analyzer', 'jurassicreborn:dna_processor', 'jurassicreborn:dna_digitizer', 'jurassicreborn:dna_assembler', 'jurassicreborn:cultivator_white']),
]
leak_rows = []
for name, ban, targets in LEAKS:
    r_b, h_b = fixed_point(seeds, frozenset(ban))
    leaked = [t for t in targets if t in r_b]
    if not leaked:
        leak_rows.append(f'| {name} | holds |')
    else:
        def chain(t, n=0):
            out = []
            while t in h_b and h_b[t] != 'gathered' and n < 8:
                out.append(f'`{t}` ← `{h_b[t]}`'); n += 1
                p = next((q for q in parsed if q['id'] == h_b[t]), None)
                if not p: break
                nxt = [sorted(x & r_b)[0] for x in p['slots'] if (x & r_b)]
                t = next((x for x in nxt if x not in ('minecraft:crafting_table',) and h_b.get(x) not in (None, 'gathered')), None)
                if not t: break
            return '; '.join(out[:4])
        leak_rows.append(f'| {name} | **LEAKS**: ' + ' / '.join(f'{t} via {chain(t)}' for t in leaked[:2]) + ' |')

unreach = sorted(i for i in ALL_ITEMS if i not in reach)
ns_count = collections.Counter(i.split(':')[0] for i in unreach)
types_unmapped = collections.Counter(p['type'] for p in parsed if p['type'] not in M and not p['type'].startswith(('minecraft:crafting', 'loot', 'kubejs:', 'minecraft:')))
with open(OUT, 'w') as f:
    f.write(f'# Qmod reachability report\n\nRecipes parsed: {len(parsed)} · seeds (gatherable): {len(seeds)} · reachable items/fluids: {len(reach)} · items in game: {len(ALL_ITEMS)} · unreachable items: {len(unreach)}\n\n')
    f.write('## Milestones\n\n| Milestone | Item | Result |\n|---|---|---|\n' + '\n'.join(rows) + '\n\n')
    f.write('## Gate leak tests\n\n| Gate | Result |\n|---|---|\n' + '\n'.join(leak_rows) + '\n\n')
    if details:
        f.write('## Why blocked\n\n' + '\n\n'.join(details) + '\n\n')
    f.write('## Unreachable items by mod (top 30)\n\n' + '\n'.join(f'- {ns}: {c}' for ns, c in ns_count.most_common(30)) + '\n\n')
    f.write('## Recipe types with no machine mapping (assumed free; top 40)\n\n' + '\n'.join(f'- {t}: {c}' for t, c in types_unmapped.most_common(40)) + '\n\n')
    f.write('## Unknown tags ignored (top 20)\n\n' + '\n'.join(f'- {t}: {c}' for t, c in unknown_tags.most_common(20)) + '\n')
json.dump({'unreachable': unreach, 'how': how}, open(OUT.replace('.md', '.json'), 'w'))
print(open(OUT).read()[:6000])
