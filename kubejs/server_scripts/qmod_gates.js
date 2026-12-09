// Qmod progression gates (light): only each mod's entry items need parts from the previous step.
// Chain: Create brass -> Immersive Engineering -> Mekanism -> AE2 -> Northstar rockets.
// Side gates: SFM + Advanced Peripherals after brass; Big Cannons + Aeronautics aircraft after Mekanism.
// Jurassic Reborn's DNA lab after Mekanism.
// Not gated on purpose: ComputerCraft itself, TaCZ guns, Sable Cars, Ars Nouveau (parallel path).

ServerEvents.recipes(event => {
  // Immersive Engineering: needs Create brass
  event.replaceInput({ id: 'immersiveengineering:crafting/hammer' }, '#c:ingots/iron', 'create:brass_ingot')
  event.replaceInput({ id: 'immersiveengineering:crafting/light_engineering' }, '#c:ingots/copper', 'create:precision_mechanism')

  // Mekanism: first machine needs IE steel
  event.replaceInput({ id: 'mekanism:metallurgic_infuser' }, '#c:ingots/iron', '#c:ingots/steel')

  // AE2: Inscriber needs a Create precision mechanism and a Mekanism circuit
  event.remove({ id: 'ae2:network/blocks/inscribers' })
  event.shaped('ae2:inscriber', [
    'IPI',
    'M C',
    'IPI'
  ], {
    I: '#c:ingots/iron',
    P: 'minecraft:piston',
    M: 'create:precision_mechanism',
    C: 'mekanism:basic_control_circuit'
  }).id('qmod:gates/ae2_inscriber')

  // Northstar: rocket station needs late Mekanism and AE2
  event.replaceInput({ id: 'northstar:mechanical_crafting/rocket_station' }, 'northstar:circuit', 'mekanism:elite_control_circuit')
  event.replaceInput({ id: 'northstar:mechanical_crafting/rocket_station' }, 'northstar:targeting_computer', 'ae2:engineering_processor')

  // After brass: Super Factory Manager, Advanced Peripherals
  event.replaceInput({ id: 'sfm:manager' }, 'minecraft:repeater', 'create:precision_mechanism')
  event.replaceInput({ id: 'advancedperipherals:peripheral_casing' }, 'minecraft:iron_bars', 'create:brass_sheet')

  // After Mekanism: Create Big Cannons, Create Aeronautics aircraft
  for (const id of ['createbigcannons:cannon_mount', 'createbigcannons:cannon_builder']) {
    event.replaceInput({ id: id }, 'create:andesite_casing', 'mekanism:steel_casing')
  }
  for (const id of ['aeronautics:propeller_bearing', 'aeronautics:gyroscopic_propeller_bearing']) {
    event.replaceInput({ id: id }, 'create:brass_casing', 'mekanism:steel_casing')
  }
  event.replaceInput({ id: 'aeronautics:adjustable_burner' }, 'create:andesite_alloy', 'mekanism:alloy_infused')
  // Jurassic Reborn: every lab machine, keyboard and screen is built from Reborn's own circuits,
  // so its basic circuit needs a Mekanism circuit (the DNA lab comes after Mekanism).
  // Fossils stay free to find; Reborn has no wild dinosaur spawns without its separate addon.
  event.replaceInput({ id: 'jurassicreborn:basic_circuit' }, 'minecraft:redstone', 'mekanism:basic_control_circuit')
})
