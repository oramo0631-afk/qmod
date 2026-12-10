# Qmod reachability report

Recipes parsed: 20951 · seeds (gatherable): 1239 · reachable items/fluids: 10952 · items in game: 24042 · unreachable items: 13171

## Milestones

| Milestone | Item | Result |
|---|---|---|
| Create: andesite alloy | `create:andesite_alloy` | reachable (via `gathered`) |
| Create: brass ingot | `create:brass_ingot` | reachable (via `create:mixing/brass_ingot`) |
| Create: precision mechanism | `create:precision_mechanism` | reachable (via `create:sequenced_assembly/precision_mechanism`) |
| IE: engineer's hammer | `immersiveengineering:hammer` | reachable (via `immersiveengineering:crafting/hammer`) |
| IE: light engineering block | `immersiveengineering:light_engineering` | reachable (via `immersiveengineering:crafting/light_engineering`) |
| IE: steel ingot | `immersiveengineering:ingot_steel` | reachable (via `immersiveengineering:blastfurnace/steel`) |
| IE: heavy engineering block | `immersiveengineering:heavy_engineering` | reachable (via `immersiveengineering:crafting/heavy_engineering`) |
| Mekanism: metallurgic infuser | `mekanism:metallurgic_infuser` | reachable (via `mekanism:metallurgic_infuser`) |
| Mekanism: basic control circuit | `mekanism:basic_control_circuit` | reachable (via `mekanism:control_circuit/basic`) |
| Mekanism: steel casing | `mekanism:steel_casing` | reachable (via `mekanism:steel_casing`) |
| Mekanism: elite control circuit | `mekanism:elite_control_circuit` | reachable (via `mekanism:control_circuit/elite`) |
| Mekanism: ultimate control circuit | `mekanism:ultimate_control_circuit` | reachable (via `mekanism:control_circuit/infused_ultimate`) |
| AE2: inscriber | `ae2:inscriber` | reachable (via `qmod:gates/ae2_inscriber`) |
| AE2: logic processor | `ae2:logic_processor` | reachable (via `ae2:inscriber/logic_processor`) |
| AE2: engineering processor | `ae2:engineering_processor` | reachable (via `ae2:inscriber/engineering_processor`) |
| AE2: ME controller | `ae2:controller` | reachable (via `ae2:network/blocks/controller`) |
| SFM: manager | `sfm:manager` | reachable (via `sfm:manager`) |
| Advanced Peripherals: casing | `advancedperipherals:peripheral_casing` | reachable (via `advancedperipherals:peripheral_casing`) · also in loot `advancedperipherals:chest/scientist_common` |
| ComputerCraft: computer | `computercraft:computer_normal` | reachable (via `computercraft:computer_normal`) |
| ComputerCraft: turtle | `computercraft:turtle_normal` | reachable (via `computercraft:turtle_normal`) |
| Big Cannons: cannon mount | `createbigcannons:cannon_mount` | reachable (via `createbigcannons:cannon_mount`) |
| Aeronautics: propeller bearing | `aeronautics:propeller_bearing` | reachable (via `aeronautics:propeller_bearing`) |
| Northstar: rocket station | `northstar:rocket_station` | reachable (via `northstar:mechanical_crafting/rocket_station`) |
| Reborn: basic circuit | `jurassicreborn:basic_circuit` | reachable (via `jurassicreborn:basic_circuit`) · also in loot `jurassicreborn:structure/visitor_centre/control_room` |
| Reborn: incubator | `jurassicreborn:incubator` | reachable (via `jurassicreborn:incubator`) |
| Reborn: DNA analyzer | `jurassicreborn:dna_analyzer` | reachable (via `jurassicreborn:dna_analyzer`) |
| Reborn: DNA processor | `jurassicreborn:dna_processor` | reachable (via `jurassicreborn:dna_processor`) |
| Reborn: DNA digitizer | `jurassicreborn:dna_digitizer` | reachable (via `jurassicreborn:dna_digitizer`) · also in loot `jurassicreborn:structure/geneticist_house` |
| Reborn: DNA assembler (hybrids) | `jurassicreborn:dna_assembler` | reachable (via `jurassicreborn:dna_assembler`) |
| Reborn: cultivator | `jurassicreborn:cultivator_white` | reachable (via `jurassicreborn:cultivator_white`) |
| Numismatics: depositor | `numismatics:brass_depositor` | reachable (via `numismatics:crafting/brass_depositor`) |
| Ars Nouveau: enchanting apparatus | `ars_nouveau:enchanting_apparatus` | reachable (via `ars_nouveau:enchanting_apparatus`) |
| TaCZ: gun smith table | `tacz:gun_smith_table` | reachable (via `tacz:gun_smith_table`) |
| Steam n Rails: track | `create:track` | reachable (via `create:sequenced_assembly/track`) |

## Gate leak tests

| Gate | Result |
|---|---|
| IE needs Create brass | holds |
| Mekanism needs IE | holds |
| AE2 processors need Mekanism | holds |
| Rockets need AE2 | holds |
| Cannons + aircraft need Mekanism | holds |
| SFM + Advanced Peripherals need brass | holds |
| Reborn lab needs Mekanism | holds |

## Unreachable items by mod (top 30)

- chipped: 6960
- jurassicreborn: 3460
- immersiveengineering: 301
- upgrade_aquatic: 246
- twilightforest: 244
- minecraft: 222
- railways: 184
- mekanism: 157
- ars_nouveau: 137
- aether: 118
- cataclysm: 112
- createbigcannons: 106
- create: 104
- northstar: 90
- naturalist: 84
- supplementaries: 76
- ae2: 66
- easy_npc: 54
- deeperdarker: 51
- storagedrawers: 39
- tacz_c: 29
- friendsandfoes: 27
- lightmanscurrency: 27
- mekanismtools: 23
- create_dragons_plus: 21
- farmersdelight: 21
- sablecars: 21
- aeronautics: 20
- create_connected: 18
- mca: 18

## Recipe types with no machine mapping (assumed free; top 40)

- framedblocks:frame: 204
- jurassicreborn:cleaning: 93
- mekanism:mek_data: 86
- ars_nouveau:glyph: 85
- ars_nouveau:enchanting_apparatus: 82
- create:item_application: 68
- sliceanddice:cutting: 63
- ae2:storage_cell_upgrade: 60
- createaddition:charging: 53
- framedblocks:rotate_shape: 44
- sophisticatedstorage:storage_tier_upgrade: 40
- sophisticatedcore:upgrade_next_tier: 38
- twilightforest:drying: 35
- farmersdelight:cooking: 28
- ars_nouveau:crush: 26
- computercraft:impostor_shaped: 24
- mekanism:chemical_conversion: 24
- lightmanscurrency:crafting_wallet_upgrade: 22
- ars_nouveau:dye: 22
- immersiveengineering:hammer_crushing: 20
- immersiveengineering:shaped_fluid: 18
- sophisticatedstorage:shulker_box_from_vanilla_shapeless: 17
- createaddition:rolling: 16
- computercraft:impostor_shapeless: 16
- ars_nouveau:imbuement: 13
- createbigcannons:melting: 12
- mekanismtools:paxel: 11
- aether:enchanting: 10
- infinity:collision_portal: 10
- aether:freezing: 9
- northstar:freezing: 9
- cataclysm:weapon_fusion: 8
- immersiveengineering:turn_and_copy: 8
- ae2:entropy: 8
- ae2:transform: 8
- sophisticatedstorage:storage_tier_upgrade_shapeless: 8
- create_dragons_plus:ending: 7
- lightmanscurrency:coin_mint: 6
- create_enchantment_industry:grinding: 6
- sophisticatedstorage:shulker_box_from_chest: 6

## Unknown tags ignored (top 20)

- tag?:mekanism:carbon: 625
- tag?:mekanism:redstone: 419
- tag?:mekanism:gold: 204
- tag?:mekanism:water_vapor: 184
- tag?:mekanism:tin: 164
- tag?:mekanism:diamond: 124
- tag?:cofh_core:crafting/locks: 9
- tag?:mekanism:refined_obsidian: 6
