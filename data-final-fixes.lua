-- The upstream subgroup has a literal display name despite defining a locale key.
local subgroups = data.raw["item-subgroup"]
local rocket_turrets = subgroups and subgroups["rocket-turrets"]
if mods["upgraded-rocket-turrets"] and rocket_turrets and rocket_turrets.localised_name == "火箭炮塔" then
  rocket_turrets.localised_name = {"subgroup-name.rocket-turrets"}
end
