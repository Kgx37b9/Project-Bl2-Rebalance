# GaigeRebalance 1.0

A Borderlands 2 PythonSDK mod by **Kgx37b9** that rebalances Gaige and Deathtrap with elemental, Anarchy and reload synergies, level-based Deathtrap damage and new defensive options.

Includes native class-mod rank support and HUD indicators for temporary buffs, stacks and Helping Hand's rescue cooldown.

## Skill changes

| Skill | Changes |
| --- | --- |
| The Stare and One Two Boom | Inherit Deathtrap's melee damage bonuses, including the native flat melee/roid contribution. Retain their original damage types, skill behavior and native general/elemental modifiers. Use their own linear level progression: +40% damage at level 1 to +300% at level 80 OP10, replacing the ordinary Deathtrap progression. Roid still applies. |
| One Two Boom (passive bonus) | Also grants Gaige +15% Shock Damage, including Electrocute damage. Original orb behavior remains. |
| Helping Hand (formerly Explosive Clap) | Gaige regenerates 2% of her maximum health per second while Deathtrap is active. Entering Fight for Your Life while Deathtrap is active ends his duration, starts his normal cooldown and revives Gaige. Rescue cooldown: 90 seconds. Its skill icon and a duration indicator appear on the HUD while the rescue is on cooldown. Replaces the old attack and passive Explosive Damage bonus. |
| Death From Above | Swaps positions with The Nth Degree. Increases the Gun Damage bonus granted by Anarchy by 10% per effective rank (+50% at 5/5). Each stack grants 3% Gun Damage with this skill at 5/5, compared with the 2% base. Replaces the former Critical Hit Damage effect; no additional condition or timed buff. |
| Unstoppable Force | Kill Skill: +9% Reload Speed per rank and regeneration of 1% Maximum Shield per second per rank. Replaces the old Movement Speed bonus; native trigger and duration remain. |
| Robot Rampage | Retains its native melee/roid damage path and Deathtrap damage bonuses. Summoning Deathtrap grants one native Anarchy gain, supporting Rational Anarchist and Typecast Iconoclast. With Rational Anarchist and no stacks, the initial gain remains 25; ordinary gains can become two or three through Typecast. |
| The Nth Degree | Swaps positions with Death From Above; original effects remain. |
| Deathtrap cooldown | Base cooldown reduced from 60 to 40 seconds; cooldown-rate bonuses still apply. |
| The Stare (passive bonus) | Gaige gains +25% Status Effect Chance for Shock, Burn, Corrode and Slag. |
| Deathtrap damage | An additional damage multiplier rises linearly from +15% at level 1 to +150% at level 80 OP10 (effective level 90). Follows the game's global level scaling. The Stare and One Two Boom use their separate progression listed above. |
| Interspersed Outburst | Generates the first of up to 10 stacks 1.8 seconds after firing stops, then one stack every 0.85 seconds. Each confirmed shot spends one available stack and delays passive generation. A charged shot gains +25% of the weapon’s base damage per effective rank as Amp Damage and can deal a separate Slag hit at 2 times its native damage per stack against any enemy. Slag Chance is 4% per effective rank (20% at 5/5). Gaige’s successful status applications still grant one stack, or two for Electrocute. The original proc particle is limited independently of the shot and its damage. |
| Buck Up | Grants +20% passive Shield Capacity. When Gaige's shield is depleted, restores 35% of her Maximum Shield, with a 25-second cooldown. Acts directly on Gaige and replaces Deathtrap's old shield restoration ability. The original Buck Up icon and a duration indicator appear on the HUD during its cooldown, using an available slot. |
| Myelin | +6% Shield Capacity and 5% Elemental Resistance per rank. Resistance covers shock, corrosive and incendiary impact and status damage. At 5/5: +30% Shield Capacity and 25% Elemental Resistance. |
| Wires Don't Talk | +2% Elemental Damage per rank, with total bonuses of +5% direct Shock Damage and +10% Electrocute Damage per rank instead of adding the elemental bonus again to those channels. At 5/5: +10% to other elemental channels, +25% Shock and +50% Electrocute. Preview order: Elemental Damage, Shock Damage, Electrocute Damage. Class-mod ranks are supported. |
| Cooking Up Trouble | Completed reloads restore 6% of Maximum Health per rank (30% at 5/5). Replaces the old full-magazine regeneration. |
| Fancy Mathematics | Shield Recharge Delay and Shield Recharge Rate bonuses scale with missing shields instead of missing health. Original values are preserved. |
| The Better Half | Fire Rate rises from zero with a full magazine to +10% per rank at half a magazine or less (+50% at 5/5). |
| Made of Sterner Stuff | Taking damage grants 2.4% Damage Resistance per rank per stack, up to five stacks. Hits refresh the 10-second duration. At 5/5 and five stacks: 60% native resistance bonus. Removes the old passive and Deathtrap bonuses. The original skill icon appears in the HUD with the active stack count (1-5). |
| Upshot Robot | Swaps positions with Sharing is Caring. Retains the native kill-triggered Deathtrap duration extension. Each stack grants Gaige +10% Gun Damage and grants both Gaige and Deathtrap +10% Melee Damage, up to 15 stacks. Further kills retain the native duration extension. |
| Sharing is Caring | Moves to Upshot Robot's former position (third tier, center). Its effect is unchanged. |
| More Pep | Grants +4% status application chance per rank for Burn, Corrode and Slag, and +8% for Electrocute, using the native relative chance modifiers. Also adds +40% duration per rank to Electrocute effects applied by Gaige (+200%, or 3x duration, at 5/5). Duration of other elements is unchanged. |
| Strength of Five Gorillas | Replaces the old melee effects with +4% multiplicative damage per rank for Gaige and Deathtrap. |
| 20% Cooler | Critical hits reduce Deathtrap's remaining cooldown by 0.4 seconds per rank (2 seconds at 5/5), replacing the passive Cooldown Rate bonus. |
| Electric Cherry | Renames Shock and AAAGGGHHH. The reload Shock nova has a 12-meter radius (1200 game units using this project's distance convention) and deals 2.5 times its original impact and Electrocute damage. Reloading an empty magazine triples that damage again (7.5 times the original base). Grants +20% passive Reload Speed. |
| Electrical Burn | Applying or renewing a Status Effect on an enemy grants Gaige +2% Gun Damage per effective rank per stack, up to 10 stacks (+100% at 5/5 with 10 stacks). All stacks expire together 8 seconds after the last successful status application. Further applications refresh that duration, including at the stack cap. The HUD shows the active stack count. |
| Smaller, Lighter, Faster | +10% Reload Speed and -2% Magazine Size per rank. At the native 4/4 maximum: +40% Reload Speed and -8% Magazine Size. |
| Preshrunk Cyberpunk | Adds 10 to the maximum Anarchy stack count per rank instead of 50 (+50 stacks at 5/5). |
| Annoyed Android | Grants Gaige +7% Movement Speed per rank, doubled while reloading and for 6 seconds after completing a reload (+35% normally and +70% during the bonus at 5/5). Further completed reloads refresh without stacking; cancelled reloads do not grant the post-reload duration. The original skill icon appears in a free HUD slot during the doubled bonus and tracks its remaining duration. Deathtrap retains its original Movement Speed bonus. Gaige passively gains +0.2% Weapon Swap Speed per rank per Anarchy stack (+50% at 5/5 with 50 stacks). |
| Typecast Iconoclast | Each ordinary Anarchy stack gain grants a guaranteed second stack, plus a 7% chance per effective rank of a third (35% at 5/5; 77% at 11/5; chance capped at 100%). Bonus stacks cannot trigger this effect again and respect the maximum Anarchy cap. When Rational Anarchist is allocated, its initial gain from zero remains native and grants 25 stacks; Typecast applies to subsequent ordinary gains. |
| Rational Anarchist | Retains its original 25-stack grant when gaining Anarchy from zero, including with Typecast Iconoclast allocated. |
| Anarchy | Base maximum reduced to 50 stacks; each stack grants +2% Gun Damage (+100% at 50 stacks, before Death From Above). Preshrunk Cyberpunk still adds +10 maximum stacks per rank. When Discord is unavailable, partial reloads preserve stacks outside combat and retain native losses during combat. With Discord available, partial reloads still toggle Discord inside and outside combat. Original Accuracy penalty, gain triggers, Discord costs, Fight for Your Life losses and HUD remain. |
| Evil Enchantress | Kill Skill. Gun hits deal an additional Shock hit equal to 5% of confirmed shot damage per effective rank (25% at 5/5). Replaces the old status damage bonus and retains the native activation, duration and renewal.  Against Motor Mama's bike, this additional Shock damage is nonlethal so native attacks can trigger scripted destruction safely. |
| Discord | Moves to the Ordered Chaos capstone position, swapping with With Claws. While active, grants +50% Fire Rate, +115% Accuracy and +40% Critical Hit Damage, and regenerates 5% of Maximum Health per second. Consumes one Anarchy stack every 2.2 seconds. Reload toggling is unchanged. |
| Mind Shock (formerly Shock Storm) | Critical hits grant +3% Critical Hit Damage per rank per stack, up to 3 stacks for 10 seconds. Further critical hits refresh the duration; 5/5 with 3 stacks grants +45%. Applies to gun and melee critical damage. Gun critical hits also have an 8% chance per effective rank to Electrocute the enemy using the weapon’s base damage (40% at 5/5). The original icon shows the active stack count on the HUD, reserving space for other skills. Replaces the old electrical nova. |
| With Claws | Moves to Discord's former position (third tier, center). Claw Melee Damage increases to 4% per Anarchy stack. Original attacks, healing and stack consumption remain. While allocated, adds a fixed 0.35 seconds to the interval between Anarchy stack losses in Fight For Your Life (native 0.5 seconds becomes 0.85 seconds). Discord decay is unchanged. |
| Potent as a Pony | Removes Gaige's old Maximum Health bonus. Deathtrap gains +10% Maximum Health and +4% Damage per rank. While her Deathtrap is alive and able to take damage, 5% of Gaige's damage per rank is transferred to him. At 5/5: +50% Deathtrap Health and +20% Deathtrap Damage; a 100-damage hit becomes 75 to Gaige and 25 to Deathtrap. |
| Make It Sparkle | Retains the original Deathtrap elemental infusion and grants Gaige +20% passive Elemental Amp Damage, a separate multiplier for Gaige that applies to Fire, Shock, Corrosive, Explosive and Slag, plus Burn, Electrocute and Corrode damage. Deathtrap does not need to be active for this passive bonus. Electrocuted enemies take 25% more damage from Gaige and her Deathtrap, multiplicative with Strength of Five Gorillas and Deathtrap's level progression, only while Electrocute is active. Any author can apply the Electrocute; allies do not receive this vulnerability bonus. The original HUD icon stays visible while an observed enemy remains electrocuted and follows renewals of that status. |

The native effective rank includes class-mod points without adding equipment bonuses twice. Registered effects refresh when rank or equipment changes; stable effects are not repeatedly rewritten.

## Class-mod changes

| Class mod | Changes |
| --- | --- |
| Legendary Anarchist | Swaps Myelin for Death From Above and Strength of Five Gorillas for Preshrunk Cyberpunk. The three other skill bonuses, native Gun Damage bonus and Accuracy penalty use their original values. |
| Legendary Mechromancer | Swaps More Pep for Mind Shock (formerly Shock Storm). The five other skill bonuses and the native Cooldown Rate bonus use their original values. |

## Requirements

- Borderlands 2 with Gaige available.
- The modern Borderlands Python SDK and SDK Mod Manager.

No other rebalance mod is required.

## Installation

Install **one** copy of the mod:

- Packaged release: place `GaigeRebalance.sdkmod` in the game's `sdk_mods` directory.
- Unpacked release: place the complete `GaigeRebalance` folder in `sdk_mods`, keeping `__init__.py` and `pyproject.toml` together.

If you used a development build, replace that copy with the 1.0 package while the game is closed. Launch the game and enable **GaigeRebalance** in the Mod Manager. Restart the game after updating or disabling the mod to reload native skill definitions.

## Known compatibility

Disable overlapping Gaige skill, Anarchy, skill-tree and legendary class-mod changes from other mods. Changes from multiple mods to the same native definitions can overwrite each other. Maintenance targets solo/host authority; co-op has not been validated. Technical validation is documented in [DEVELOPMENT.md](DEVELOPMENT.md). Enemy resistance and status removal affect how long Electrocute and the Make It Sparkle indicator last. In the solo raid test, Terramorphous received 1.5 seconds of Electrocute with More Pep at 10/5.

The module is independent of the other character rebalances and Endgame e QoL Rebalance. It does not import their modules.

## Documentation

- [CHANGELOG.md](CHANGELOG.md): version and balance history.
- [DEVELOPMENT.md](DEVELOPMENT.md): technical decisions, investigations and validation limits.

## Credits

- **Kgx37b9**: project author.
- **Borderlands PythonSDK / bl-sdk contributors**: SDK and mod infrastructure.
- **Gearbox Software / Borderlands 2**: native game behavior, assets and icons.

## License

Personal gameplay use of the official, unmodified release is permitted. Prior written permission from **Kgx37b9** is required to reuse original code or other original material. Redistribution and modified releases are not permitted. Third-party material retains its own terms. See [LICENSE.md](LICENSE.md).
