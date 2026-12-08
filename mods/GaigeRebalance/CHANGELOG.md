# Changelog

## 1.0 - Public release

- Move Weapon Swap Speed from Discord to Annoyed Android. Annoyed Android passively grants +0.2% per rank per Anarchy stack.

- Legendary Anarchist grants Preshrunk Cyberpunk in the slot previously assigned to Annoyed Android during development.
- Display Discord's Critical Hit Damage bonus with its positive sign.
- 20% Cooler removes 0.4 seconds of Deathtrap cooldown per effective rank on a critical hit. Interspersed Outburst grants Amp Damage equal to 25% of weapon base damage per effective rank.
- Rebalance Gaige's Anarchy, elemental, critical-hit, reload and defensive skills, with updated class-mod support and HUD indicators.
- Add separate level-based damage scaling for Deathtrap and his special attacks. Helping Hand trades Deathtrap's remaining duration for a rescue from Fight for Your Life.
- Update the skill bonuses of Legendary Anarchist and Legendary Mechromancer. Both class mods use their native item stats. See [README.md](README.md) for the complete release balance.
- Limit projectile damage tracking to Gaige's shots, preserve launch damage through projectile reinitialization, and coalesce duplicate Mind Shock applications before repeated target checks.
- Preserve the current skill state while the game is paused instead of resetting maintenance on each refresh.

## Development history

These entries document development builds and experiments. The public release is numbered 1.0. The release README describes the resulting balance.

### 1.0.31 - Mind Shock application fix

- Pass the original damage-source class when applying Electrocute from Mind Shock, so successful procs can apply or renew the status used by Make It Sparkle.

### 1.0.30 - The Stare

- The Stare grants Gaige +25% Status Effect Chance for Shock, Burn, Corrode and Slag.

### 1.0.29 - Outburst and Mind Shock

- Interspersed Outburst caps at 10 stacks and generates subsequent stacks every 0.85 seconds. Charged shots gain Amp Damage equal to 30% of weapon base damage per effective rank.
- Gun critical hits with Mind Shock have an 8% chance per effective rank to apply Electrocute using weapon base damage. The critical damage stacks retain their existing behavior.
- Remove the extra Electrocute passive from The Stare. Deathtrap retains its native attack.

### 1.0.28 - Make It Sparkle HUD

- Keep the Make It Sparkle icon visible while an observed enemy remains electrocuted, including when Shock is refreshed close to expiration.
- Show the icon promptly for short Electrocute applications and recover already-active Electrocute when the target takes damage.

### 1.0.27 - Legendary Mechromancer

- Replace the bonus to More Pep with Mind Shock.
- Grant +45% Gun Damage and +35% Cooldown Rate at item level 80. Both bonuses scale with item level.

### 1.0.26 - Legendary Anarchist

- Replace Gun Damage and the Accuracy penalty with Reload Speed, scaling with the item's level to +55% at level 80.
- Swap Myelin for Death From Above and Strength of Five Gorillas for Annoyed Android. Keep the other three skill bonuses and their native grade scaling.

### 1.0.25 - Anarchy tuning

- Reduce Anarchy's base Gun Damage from 2.5% to 2% per stack. At rank 5, Death From Above raises this to 3% per stack.

### 1.0.24 - Outburst and Death From Above tuning

- Interspersed Outburst grants Amp Damage equal to 20% of the weapon's base damage per effective rank on a charged shot.
- Death From Above increases Anarchy's Gun Damage bonus by 10% per effective rank. At rank 5, each Anarchy stack grants 3.75% Gun Damage.

### 1.0.23 - Interspersed Outburst balance

- Cap the reserve at 15 stacks. Each confirmed shot delays passive generation by 1.8 seconds, with 0.6 seconds between subsequent passive stacks.
- Set separate Slag damage to 2 times the native damage of one stack against every enemy.
- Charged shots gain Amp Damage equal to 10% of the weapon's base damage per effective rank. Status-based recovery and Slag Chance keep their existing rules.

### 1.0.22 - Elemental skill tuning

- Evil Enchantress adds 5% Shock Damage per effective rank on confirmed gun hits.
- Wires Don't Talk grants 2% per rank to its non-Shock elemental channels. Direct Shock and Electrocute grant 5% and 10% per rank.
- Electrical Burn grants 2% Gun Damage per rank per stack and now supports up to 10 stacks in gameplay and on the HUD. The full-stack bonus at rank 5 is 100%.

### 1.0.21 - Interspersed Outburst confirmed-shot consumption

- Spend one available charge per confirmed primary weapon shot, including a miss. Publish shot debits with the existing charge update, independent of projectile count, ammunition cost and visual callbacks.
- Delay passive generation after a shot. Apply bonus damage on the attributed hit using the native initializer for one charge, including shots that empty the reserve.

### 1.0.20 - Interspersed Outburst charge consumption

- Restore charge consumption on delayed lightweight-projectile hits that the engine attributes directly to the weapon. Confirm the launch during the original shot and skip overlapping hits whose shot cannot be distinguished.

### 1.0.19 - Interspersed Outburst shot and particle safeguards

- Keep additional projectiles tied to their original shot when the engine exposes their parent. Skip impacts whose shot cannot be identified.
- Require one matching reservation for the native damage, visual and charge consumption. Reject repeated callbacks and expired reservations.
- Keep the original weapon particle and wait for the previous emitter to finish. Use a conservative interval when its activation cannot be observed.

### 1.0.18 - The Stare duplicate status guard

- Apply identical extra shocks at most once per update for the same target, hit region, damage source and base damage. Reuse the effect lookup within each batch.

### 1.0.17 - Outburst damage tuning

- Increase damage per charge to 2.5x native damage. Against bosses and champions, add 20% of that base per effective rank, reaching 5x at rank 5 and 7.5x at rank 10.

### 1.0.16 - Raid build tuning

- Made of Sterner Stuff lasts 10 seconds.
- Interspersed Outburst starts generating after 1 second, with 0.5 seconds between stacks.
- Electrical Burn grants 4% Gun Damage per rank per stack, up to 100% at 5/5 with five stacks.
- Make It Sparkle's 20% passive elemental bonus is now a separate Elemental Amp multiplier for Gaige. Against an electrocuted target, it combines with the 25% vulnerability for a 1.50x elemental multiplier.
- 130 focused tests passed. In-game validation is pending.

### 1.0.15 - The Stare

- Replace the passive Status Effect Damage bonus. Gaige now applies Electrocute when she successfully applies Slag, Ignite, or Corrosion. Electrocute uses the triggering source's base status damage and the native Shock duration. Deathtrap retains The Stare attack.
- 39 focused automated tests passed. In-game validation is pending.

### 1.0.14 - Made of Sterner Stuff tuning

- Increase Damage Resistance from 2% to 2.4% per rank per stack, for 60% native resistance at 5/5 and five stacks. The skill card shows one decimal place.

### 1.0.13 - Gaige healing tuning

- Cooking Up Trouble restores 6% of maximum health per rank on a completed reload, up from 5%.
- Helping Hand regenerates 2% of Gaige's maximum health per second while Deathtrap is active. The rescue retains its 90-second cooldown.
- 47 focused tests passed. In-game validation is pending.

### 1.0.12 - Electrical Burn duration

- Electrical Burn stacks now share an 8-second duration. Each confirmed status application refreshes the buff, including at 5 stacks. All stacks expire together.
- 19 focused tests passed. In-game validation is pending.

### 1.0.11 - Electrical Burn stacks, 7 December 2026

- Replace Electrical Burn's elemental amp with +5% Gun Damage per effective rank per stack when Gaige successfully applies or renews a status on an enemy. Five stacks reach +125% at 5/5.
- Each stack lasts 6 seconds independently. At the cap, a new stack replaces the oldest. The HUD displays the live count.
- 56 focused automated tests passed. In-game validation is pending.

### 1.0.10 - Outburst description correction, 7 December 2026

- Use a private zero-based attribute for the ranked powerful-enemy damage preview: +25% per rank, +125% at rank 5, +250% at rank 10. Native Weapon Damage is no longer used for this preview.
- Keep only the intended damage/fixed Maximum Stacks and Slag Chance presentations, removing the obsolete Max Stacks row. Gameplay damage and stack limits are unchanged.
- Validation: 70 focused tests passed; in-game description confirmation pending.

### 1.0.9 - Outburst rank progression, 7 December 2026

- Fix Interspersed Outburst's maximum at 25 stacks for every allocated rank, including class-mod ranks and both passive/status generation.
- Set native per-stack damage to 2x against regular enemies. Bosses and champions receive an additional +25% of that base per effective rank: 2.5x at rank 1, 4.5x at rank 5, 7x at rank 10.
- Update the ranked preview to show the powerful-enemy damage bonus and fixed stack cap. Preserve one proc per shot, the bounded original visual, generation delays and rank-based Slag Chance.
- Validation: 69 focused automated tests passed; in-game validation pending.

### 1.0.8 - Electrical Burn tuning and HUD, 7 December 2026

- Increase Electrical Burn's multiplicative Elemental Damage from5% to7% per effective rank (35% at5/5), using the same coefficient for gameplay and the skill preview.
- Retain its original HUD icon as the active-condition indicator. It follows the enemy status witness, refreshes with that condition and disappears when it ends; no additional icon or gameplay helper is introduced.
-21 focused effect/HUD checks passed, including original art, expiry, refresh, full-HUD behavior, class-mod ranks and multiplicative composition. Native confirmation remains pending.

### 1.0.7 - Electrical Burn elemental amplification, 7 December 2026

- Replace Electrical Burn's timed Gun Damage/Fire Rate effect with+5% multiplicative Elemental Damage per effective rank while an enemy has any active status effect. Statuses from any author qualify; multiple statuses/enemies do not stack the bonus.
- Apply the bonus once to each eligible elemental damage instance, including elemental weapon damage, periodic damage and Outburst. Preserve the other damage multipliers; physical damage, allies and Deathtrap do not inherit this player bonus.
- Keep the original skill icon active while the status condition is met. Reuse existing status/damage hooks, a bounded weak-target ledger, quarter-second witness checks and native HUD feedback. No new attack, world scan or per-hit skill activation.
- Remove the old nonlinear Fire Rate progression, fixed eight-second duration and Gun Damage helper effects. Preserve previous Outburst tuning and Motor Mama protection.
-171 focused/adjacent tests passed;34 directly affected checks were repeated successfully after the final lookup optimization. Native gameplay confirmation remains pending. Restart completely after updating.

### 1.0.6 - Outburst enemy tiers and Electrical Burn display, 7 December 2026

- Change Outburst's per-consumed-stack damage factor to2.25x against regular enemies and5x against enemies identified as bosses or champions. These are total factors, not cumulative category bonuses. Linked body parts may inherit the tier of their damage parent.
- Retain the weak target reference in the already admitted shot packet, including deferred native events. Classify only the damage proc, preserve a single charge per weapon shot and retain stack-count normalization, visuals, native damage and existing modifiers. Invalid, stale or unclassified targets safely use the regular factor; no new attack, timer or actor scan.
- Fix Electrical Burn's Fire Rate presentation to retain its negative sign. Its nonlinear penalty and Gun Damage coefficients are unchanged.
-113 focused tests passed. Boss classification coverage and the displayed sign still require native gameplay confirmation. NVIDIA investigation remains separate and pending; no driver/graphics settings changed.

### 1.0.5 - Motor Mama bike synthetic-death guard, 7 December 2026

- A live freeze was captured inside Evil Enchantress's additional Shock TakeDamage call targeting Motor Mama's bike. Preserve the captured stack/log/dump for investigation; the precise native stall instruction remains undetermined.
- Make this extra Shock hit nonlethal only against Motor Mama's bike, leaving at least1HP for native attacks to trigger scripted destruction. Preserve ordinary nonlethal Shock damage, other enemies and the boss's death/explosion definitions. Skip zero-damage synthetic calls.
- Include the Outburst4% Slag Chance and0.5-second status-recovery interval described below.61 targeted Enchantress/Outburst tests passed; native encounter confirmation remains pending. Restart completely after updating.

### Development note - Outburst status recovery, 7 December 2026

- Reduce Interspersed Outburst Slag Chance from 5% to 4% per effective rank (20% at 5/5), including the lower description and class-mod preview.
- Add a shared 0.5-second internal cooldown to status-triggered stack recovery. One confirmed application grants one stack, or two for Electrocute; other applications/targets during the interval grant nothing and do not extend it. Failed applications do not consume the cooldown. Keep the interval out of the in-game description.
- Preserve passive generation, shot consumption, damage and visuals. Reject cooldown events before scanning status instances; retain nested-call and travel/clock-reset guards.61 focused Outburst tests passed; native validation pending. Version unchanged.

### 1.0.4 - Ordered Chaos power progression, 22 November 2026

- Reduce Anarchy Gun Damage to 2.5% per stack; retain stack caps, accuracy penalty, generation and loss rules.
- Replace Death From Above's Critical Hit Damage with an 8% per-point increase to the Gun Damage supplied by Anarchy. At 5/5, each stack grants 3.5% total Gun Damage. Keep its current tree position and effective class-mod ranks.
- Restore a fixed 40% Critical Hit Damage bonus while Discord is active, with an updated lower description. Retain its other bonuses and stack consumption interval.
- Move more of the tree's power into later skill investment and Discord activation. Native gameplay confirmation remains pending.


### Development note - Electrical Burn revised 15% damage curve

- Increase Gun Damage to +15% per rank and update the cadence curve to (1 + 0.05 * rank) / (1 + 0.15 * rank) through rank 10, matching the revised table. The isolated skill targets +5 percentage points of firing DPS per rank.
- At 5/5: +75% Gun Damage and -28.6% Fire Rate; at 10/5: +150% and -40%. Above rank 10, keep +15% damage per rank and one additional percentage point of cadence loss (11/5: +165% damage, -41% Fire Rate). Trigger, 8-second duration, HUD and version 1.0.3 remain unchanged.

### Development note - Electrical Burn nonlinear cadence progression

- Keep +12% Gun Damage per rank and replace the linear Fire Rate penalty with the supplied rank curve: remaining cadence is (1 + 0.032 * rank) / (1 + 0.12 * rank) through rank 10. At 5/5: -27.5% Fire Rate; at 10/5: -40%.
- Above rank 10, remove one additional percentage point of cadence per rank, while Gun Damage continues at +12% per rank. At 11/5: +132% Gun Damage and -41% Fire Rate.
- Show the actual total cadence reduction in the preview, separately from the native interval coefficient. Preserve the elemental trigger, 8-second refresh and HUD. Version remains 1.0.3.

### Development note - The Better Half Fire Rate

- Restore maximum Fire Rate from 8% to 10% per rank (+50% at 5/5). Preserve the smooth magazine curve: no bonus at full magazine, maximum at half or below. Class-mod scaling is unchanged. Version remains 1.0.3.

### Development note - Wires Don't Talk elemental balance

- Add +3% Elemental Damage per rank, using the same elemental channels as Make It Sparkle. Reduce direct Shock Damage to a total of +5% and Electrocute Damage to a total of +10% per rank. The generic elemental bonus is not added a second time to either Shock channel.
- At 5/5: other elemental channels +15%, direct Shock +25%, Electrocute +50%. Reorder previews to Elemental, Shock, then Electrocute. Preserve class-mod support and cached maintenance. Version remains 1.0.3.

### Development note - Outburst charges from status effects

- Confirmed status applications by Gaige to enemies grant 1 Outburst charge, or 2 for Shock/Electrocute, respecting the existing rank-based cap. Confirmed renewals also qualify.
- Preserve passive generation, damage, visual limiter and one-charge-per-shot consumption. Batch confirmed gains into the existing generation writer, with no additional timer or native status-triggered damage. Version remains 1.0.3.

### Development note - Electric Cherry radius and base damage

- Increase the reload nova radius from 760 to 1200 game units (12 meters using the project convention).
- Increase base impact and Electrocute damage to 2.5 times the original. Preserve the additional empty-magazine x3 bonus, resulting in x7.5 original damage for an empty reload. Passive Reload Speed remains +20%. Version remains 1.0.3.

### Development note - Electrical Burn elemental damage trigger

- Replace the original shock-to-burn proc and Burn-application trigger with confirmed elemental damage dealt by Gaige to enemies. Support Incendiary, Shock, Corrosive, Explosive and Slag, including periodic damage and Outburst.
- Preserve +12% Gun Damage and -5% Fire Rate per rank; change duration to 8 seconds, refreshed without stacking. Deathtrap, allies, healing, physical damage and zero-damage events do not activate it.
- Reuse the existing timed HUD and safe player-tick processing; remove the native proc graph, damage events, chance preview and native tracked feedback. Version remains 1.0.3.

### Development note - Discord swap speed, Android movement and Electrical Burn HUD

- Move the added Weapon Swap Speed bonus from With Claws to active Discord, changing it from 1% to 0.75% per Anarchy stack. Preserve With Claws melee, healing and FFYL decay extension.
- Increase Gaige's Annoyed Android Movement Speed from 5% to 7% per rank, preserving the doubled reload bonus and 6-second post-reload duration. Deathtrap movement remains unchanged.
- Hide only Electrical Burn's native shock-to-burn proc feedback icon. Preserve the native proc and the separate timed HUD indicator for the added 10-second Gun Damage/Fire Rate buff. Version remains 1.0.3.

### Development note - Pony and Outburst balance

- Reduce Potent as a Pony Deathtrap Damage from 6% to 4% per rank (+20% at 5/5); preserve Health and damage transfer.
- Increase Interspersed Outburst initial generation wait from 1.5 to 1.9 seconds and individual consumed-stack damage from 2.8x to 3.3x. Preserve the 0.65-second repeat interval, one-stack-per-shot guard and bounded original visual. Version remains 1.0.3.

### Development note - Outburst generation balance

- Split generation into a 1.5-second initial wait after the last confirmed weapon hit on an enemy and a 0.65-second interval between subsequent stacks. Keep the single generation clock, per-shot consumption guard and bounded original visual.
- Preserve damage at 2.8 times the native individual stack damage, Slag Chance and rank-based capacity. Version remains 1.0.3.

### Development note - Outburst scheduler and multi-projectile revision

- Replace recurring native generation chains with one 0.85-second game-time clock in the existing player tick. Class-mod ranks affect the stack cap, not the number of clocks; generation does not catch up in a burst after a pause.
- Stop rejected pellet events before they can continue into damage, consumption or another delay. Reserve charges for admitted delayed procs and prevent activation itself from spending a charge.
- Group late Shared/Extra firing calls with the primary shot and recognize lightweight-bullet impacts through the native weapon impact scope. Unidentified events fail closed rather than spending an additional charge.
- Restore the original cosmetic proc particle, limited to one visual creation per second independently of damage. Keep per-stack damage, Slag chance, generation rate, cap and HUD unchanged.
- Fresh-restart Conference Call validation confirmed correct per-shot consumption, the restored visual and no reported stutters. The 60-second capture recorded 34 primary shots, 26 admitted procs, 32 stock writes, zero native generation visits, no diagnostic errors and no measured frame gaps of 100 ms or more. All 15 consumption entries retained in the bounded detailed trace have distinct shot tokens. This validates the tested interval; co-op and other weapons remain unvalidated. Version remains 1.0.3.

## Historical - Interspersed Outburst cosmetic bypass (superseded by scheduler revision)

- Bypass the native cosmetic on-weapon proc particle, which was associated with repeated stutters in the tested setup. Damage now continues directly to charge consumption; damage, Slag application, generation, one-stack-per-shot behavior and the native HUD are unchanged.
- The bypass is applied once during skill configuration. It adds no firing hook, timer or recurring particle search.
- Thirty focused checks passed. The complete mod was then tested in game without reported stutters, with no new NVIDIA 153 records during the inspected session window. This does not establish a universal graphics-driver diagnosis. Version remains 1.0.3.

### Development note - Cooking Up Trouble healing

- Reduce healing per completed reload from 6% to 5% Maximum Health per rank (25% at 5/5). Preserve the reload trigger, class-mod scaling and healing limits. Version unchanged.

### Development note - Discord Fire Rate and Accuracy

- Reduce Discord Fire Rate from 65% to 50% and increase Accuracy to 115%. Bind the main Spread preview to the same accuracy resolver as the active skill. Preserve 5% Maximum Health regeneration per second, 2.2-second stack decay, reload toggling and position. Version unchanged.

### Development note - Smaller, Lighter, Faster balance

- Reduce Reload Speed from 15% to 10% per rank (+40% at the native 4/4 maximum). Preserve the 2% Magazine Size penalty per rank and class-mod scaling. Version unchanged.

### Development note - Build identity balance pass

- Limit Upshot Robot damage stacks to 15 (up to +150% Gun/Melee Damage), preserving native kill-based Deathtrap duration extension.
- Reduce Cooking Up Trouble healing to 6% Maximum Health per rank per completed reload (30% at 5/5).
- Remove Helping Hand's added Deathtrap damage, numerical preview and damage-attribute dependency. Increase rescue cooldown and its HUD timer to 90 seconds.
- Reduce Strength of Five Gorillas multiplicative damage to 4% per rank for Gaige and Deathtrap (20% at 5/5).
- Increase Interspersed Outburst individual consumed-stack damage from 2.5x to 2.8x. Preserve stack generation, storage, one-stack-per-shot consumption and Slag chance. This supports managing stacks with strong individual shots rather than continuously increasing Fire Rate.
- Version remains 1.0.3.

### Development note - Electrical Burn balance

- Increase the temporary Gun Damage bonus from 8% to 12% per rank and the Fire Rate penalty from 4% to 5% per rank. At 5/5: +60% Gun Damage and -25% Fire Rate. Preserve the Burn trigger, 10-second duration, native proc, refresh and HUD behavior. Version unchanged.

### Development note - Linked-body extra Shock dispatch

- A new frozen-session capture confirmed that deferring Evil Enchantress alone was insufficient. The extra hit stalled inside native WillowPawn.TakeDamage when forwarding damage to a linked body's parent.
- Resolve the native damage recipient before dispatch, applying each native ModifyParentDamage conversion once. Match normalization to that recipient, preserve the deferred queue and reject cyclic, excessive, dead, friendly or stale parent chains. Emit one confirmation when this route is first used, with no per-hit logging.
- 59 focused/adjacent offline tests passed. Gameplay validation remains pending; this does not establish a fix for every periodic stutter. Version remains 1.0.3.

### Development note - Evil Enchantress native damage reentry

- Queue the extra Shock hit until the next safe player tick instead of calling native TakeDamage inside the original hit's POST callback. Preserve the 6%-per-rank calculation and dedicated damage normalization. Bound queued work and cancel stale/dead/changed-context hits. This addresses the reentry path observed in a frozen session; game validation and investigation of periodic frame stalls remain pending.

### Development note - Passive Elemental Make It Sparkle

- Increase the vulnerability of electrocuted enemies from 20% to 25%, retaining its benefits for Gaige and her Deathtrap.
- Replace +25% Slag Damage during Deathtrap with +20% passive Elemental Damage for Gaige: Fire, Shock, Corrosive, Explosive and Slag, including the corresponding Burn, Electrocute and Corrode damage channels.
- Remove the Deathtrap-dependent Slag helper, its periodic synchronization and its action-end hook. Preserve the original infusion and Electrocute-presence HUD indicator. Update the lower label to Elemental Damage. Version unchanged: 1.0.3.

### Development note - Buck Up cooldown HUD

- Show Buck Up's original skill icon with a duration indicator during its 25-second cooldown. Reuse the shared free-slot allocator, keep other skill icons reserved, and recover the remaining cooldown display after an internal reset. A full HUD does not change the shield recovery or cooldown. Version unchanged.

### Development note - Direct Buck Up shield recovery

- Retain +20% Shield Capacity. Shield depletion restores 35% of Gaige's Maximum Shield with a 25-second cooldown, without requiring Deathtrap.
- Disable the former Deathtrap healing action. Remove the unfinished recharge-window, recharge-rate and friendly-target-priority changes. Recovery uses the native shield-depletion event and a deferred application after the hit, without continuous shield polling. Update the three lower skill stats. Version unchanged: 1.0.3.

### Development note - Defensive and elemental balance

- Reduce Made of Sterner Stuff resistance to 2% per rank per stack (50% native resistance bonus at 5/5 with five stacks).
- Reduce The Better Half maximum Fire Rate to 8% per rank (40% at 5/5), preserving its magazine-based curve.
- Reduce Helping Hand Deathtrap Damage to 10%.
- Cap Upshot Robot damage stacks at 25 without capping its native kill-based duration extension.
- Increase More Pep relative status chance bonuses to 4% per rank for Burn, Corrode and Slag, and 8% for Electrocute. Preserve its added Electrocute duration. Version unchanged: 1.0.3.

### Development note - Potent as a Pony Health and Damage

- Reduce Deathtrap Maximum Health from 20% to 10% per effective rank and add 6% Deathtrap Damage per rank (+50% Health and +30% Damage at 5/5). Preserve the 5% damage transfer per rank and its diagnostic logs. Version unchanged.

### Development note - Helping Hand Deathtrap Damage

- Add +15% Deathtrap Damage while Helping Hand is allocated, with a lower numeric skill stat. Preserve the rescue, its 60-second cooldown and HUD indicator. Version unchanged.

### Development note - Conditional Make It Sparkle Slag Damage

- Grant the added +25% Slag Damage only while the owning Gaige's Deathtrap is active. Remove the modifier when Deathtrap dies or ends; keep the original infusion, Electrocute HUD indicator and 20% vulnerability for Gaige and Deathtrap unchanged. Version remains 1.0.3.

### Development note - Passive Death From Above and Ordered Chaos balance

- Swap Death From Above with The Nth Degree. Death From Above passively grants 0.1% Critical Hit Damage per effective rank per current Anarchy stack. Remove its Health-loss condition, eight-second duration, helper, timed HUD and Health/Blood Soaked Shields callbacks.
- Reduce Anarchy Gun Damage to 4% per stack.
- Increase Interspersed Outburst Slag Chance to 5% per rank.
- Reduce Typecast Iconoclast third-stack chance to 7% per rank (35% at 5/5; 77% at 11/5). Preserve its guaranteed second stack and Rational Anarchist ordering. Version unchanged.

### Development note - Annoyed Android wording

- Label the lower stats as Deathtrap Movement Speed and Buff Duration. Values and gameplay unchanged.

### Development note - Typecast Iconoclast chance

- Reduce the third-stack chance from 10% to 8% per effective rank (40% at 5/5, 88% at 11/5). Preserve the guaranteed second stack, cap, recursion guards and Rational Anarchist ordering. Version unchanged.

### Development note - 20% Cooler number formatting

- Display cooldown reduction with one decimal place (2.5 seconds at 5/5). Gameplay values unchanged. Confirm Electric Cherry retains its native 760-unit radius; empty-magazine reloads triple damage, not radius. Version unchanged.

### Development note - Deathtrap vulnerability and skill stat formatting

- Make It Sparkle's 20% vulnerability also benefits the owning Gaige's Deathtrap, multiplying separately with its level progression and Five Gorillas.
- Replace the static +20% description text with a native numeric presentation so rank coloring applies.
- Standardize Upshot Robot's lower stats as Melee Damage: +10% per stack and Gun Damage: +10% per stack, retaining native numeric formatting. Version unchanged.

### Development note - Make It Sparkle Slag and Electrocute synergy

- Remove the added +50% Gun Damage buff. Grant +25% passive Slag Damage through InstigatedAmpDamageModifier instead.
- Electrocuted enemies receive 20% more damage from Gaige while their status remains active. The multiplier is separate from Five Gorillas and benefits Gaige's damage sources; it does not extend to allies or Deathtrap. Preserve the original elemental infusion.
- Retain the HUD icon as an Electrocute-presence indicator with no gameplay effects attached. Reuse the existing damage scope and cache each target's status query per world timestamp, with bounded weak references and reset/application invalidation. Version unchanged.

### Development note - Mind Shock balance

- Mind Shock now caps at three stacks and grants 3% Critical Hit Damage per rank per stack (45% at 5/5 with three stacks). Preserve the 10-second refreshable duration and original HUD icon; update the HUD counter cap to three. Version unchanged.

### Development note - Deathtrap cooldown balance

- Increase Deathtrap base cooldown from 36 to 40 seconds.
- Increase 20% Cooler cooldown reduction per critical hit from 0.48 to 0.5 seconds per rank (2.5 seconds at 5/5). Version unchanged.

### Development note - Annoyed Android HUD

- Show the original Annoyed Android icon during its doubled Movement Speed window, including the six seconds after a completed reload. Reuse the shared free-slot HUD allocator; full HUD space does not cancel the gameplay bonus. Clean up on expiry, cancellation, travel and disable. No new hooks or timers; version unchanged.

### Development note - Electrical Burn weapon buff

- Applying Burn now grants +8% Gun Damage and -4% Fire Rate per rank for 10 seconds, replacing the Fire Rate increase. Preserve native Burn proc chance/damage, refresh behavior, class-mod ranks and the existing HUD timer. Version unchanged.

### Development note - Numerical balance pass

- Interspersed Outburst generates stacks every 0.85 seconds, updating both the native delay and shared duplicate-generation clock.
- Discord consumes one Anarchy stack every 2.2 seconds.
- Unstoppable Force Reload Speed reduced to 9% per rank; shield regeneration unchanged.
- Upshot Robot grants 10% Gun Damage to Gaige and 10% Melee Damage to Gaige and Deathtrap per stack. Duration extension unchanged. Version unchanged.

### Development note - With Claws FFYL Anarchy retention

- With Claws adds a fixed 0.35 seconds to the native 0.5-second interval between Anarchy stack losses during Fight For Your Life. The bonus does not scale with stack count or rank; Discord remains at 2.5 seconds.
- Scope the adjustment to the native FFYL delay evaluation and restore it afterward, including nested calls and reset. No additional tick hook or stack-counter writes. Version unchanged; gameplay validation pending.

### Development note - Annoyed Android passive adjustment

- Reduce Gaige's passive Movement Speed from 7% to 5% per rank. Deathtrap's native speed bonus is unchanged. The Gaige bonus doubles while reloading and for six seconds after a completed reload. Cancellation grants no post-reload duration; completed reloads refresh without stacking.

### Development note - Death From Above health-loss rework

- Discord no longer grants Critical Hit Damage; accuracy, +65% Fire Rate, 5% Health Regeneration and Anarchy decay remain.
- Replace Death From Above's explosion, critical-hit trigger and Anarchy cost with an 8-second Critical Hit Damage buff after actual Health loss, including Blood Soaked Shields. Gain +0.1% per effective rank per current Anarchy stack; further Health loss refreshes without stacking buff instances.
- Use the original skill icon and existing free-slot timed HUD allocator. Full HUD space does not disable gameplay. Retain rank/class-mod handling and cleanup on travel/disable. Version unchanged; live gameplay confirmation pending.

### Development note - Robot Rampage and The Stare

- The Stare also grants Gaige +30% passive Status Effect Damage through the native attribute. Original attack and damage progression preserved.

- Add one native Anarchy gain when an allocated Robot Rampage owner successfully summons Deathtrap. Dispatch only Anarchy's native event so Rational Anarchist and Typecast keep their normal gain ordering; no global kill notification or manual stack writes.
- Preserve Robot Rampage's existing native melee/roid initializer, melee sources and generic Deathtrap multipliers without adding a duplicate multiplier.
- Deduplicate by live action/pet weak references. Delayed spawn/manager publication retries only while pending, with a five-second timeout, using the existing maintenance hook. No additional tick hook or world scan. Version unchanged; gameplay validation pending.

### 1.0.3 - Interspersed Outburst duplicate validation cost

- Skip Sterner damage snapshots when no allocated source is available. Reject non-gun Evil Enchantress events before live rank queries; retain PRE/POST stack balance, recursion guards and post-callback revalidation. Thirty-six focused/adjacent tests passed for this follow-up.

- Reuse validated generation context for repeated calls from the same native context/source within the same world timestamp. Weak references and world/pawn checks prevent reuse across teardown or travel; reset clears the cache.
- Preserve the shared 0.7-second generation clock, effective-rank cap, per-shot consumption, damage and slag chance. No new hooks, scans, timers or stack writes.
- Forty focused/adjacent offline tests passed, including 443 duplicate requests requiring one full context validation, class-mod instances, time rewind and world changes. In-game performance remains to be measured; multi-second stalls are not established as resolved.

### 1.0.2 - Wires Don't Talk coefficient and preview recovery

- Keep Wires Don't Talk at +6% Shock Damage and +20% Electrocute Damage per effective rank. A live snapshot showed both definition coefficients back at the native 3% despite completed configuration.
- Add a cached definition/presentation check to the existing one-second maintenance. Reapply tuning only on drift and invalidate only Wires' live-effect signature.
- Explicitly bind and format the two separate percentage previews. Preserve class-mod scaling without adding equipment ranks twice.
- Twenty-three focused tests passed, including simulated native-value drift, active effect refresh and ranks 1, 5 and 11. The captured skill was unallocated; live modifier confirmation after updating still requires points in the skill.

### 1.0.1 - Rational Anarchist and Typecast compatibility

- Preserve Rational Anarchist's native first gain of 25 Anarchy stacks. Typecast no longer changes the ordinary zero-to-one output before Rational's following native check.
- Typecast resumes its guaranteed second stack and third-stack chance on subsequent ordinary gains. Without Rational allocated, Typecast still applies from zero.
- Cache Rational's definition during configuration and query its current rank only for gains from zero; no new hook, polling or manual 25-stack write.
- Sixty-three focused and adjacent offline tests passed. Confirm the initial 25-stack grant in game after updating.

### 1.0.0 - Initial public release - 2026-11-17

- Consolidate Gaige and Deathtrap's skill rebalances, native class-mod rank support and HUD indicators documented in README.md.
- Include Helping Hand's staged rescue and cooldown HUD, Typecast's native stack publication, 20% Cooler's critical-hit cooldown reduction and Discord's 2.5-second stack-loss interval.
- Remove temporary Potent as a Pony damage telemetry, rescue-stage tracing and first-proc diagnostic messages from gameplay. Retain error reporting and the bounded slow-maintenance warning.
- Update release metadata, Mod Manager description, installation instructions and compatibility notes. Correct Potent as a Pony's README example to +100% Deathtrap Health at 5/5; gameplay values are unchanged.
- Ninety-three focused and adjacent offline tests passed after diagnostic cleanup. Co-op remains unvalidated. Earlier entries below record development history, including superseded implementations.

### 0.1.63 - Discord decay interval

- Change Discord's Anarchy stack-loss interval from 1.8 to 2.5 seconds. Keep native float tolerance and the initialization regression test for Helping Hand; its rescue and cooldown are unchanged.

### 0.1.62 - Discord float precision and Helping Hand initialization

- Accept the native float32 representation of Discord's 1.8-second delay. The overly strict comparison previously rejected a valid value and stopped initialization before Helping Hand.
- Preserve rollback for rejected delay writes and invalid graph bindings. No balance changes or modifications to Helping Hand's rescue sequence.
- Thirty-one focused and adjacent tests passed, including native float32 rounding and initialization reaching Helping Hand. Live confirmation remains pending.

### 0.1.61 - Discord and 20% Cooler

- Reduce Discord's interval between Anarchy stack losses from 3 seconds to 1.8 seconds. Preserve its other effects and reload behavior.
- Replace 20% Cooler's passive Cooldown Rate with 0.48 seconds of Deathtrap cooldown reduction per effective rank on confirmed damaging critical hits (2.4 seconds at 5/5).
- Reuse the existing critical-hit callbacks and cached class-mod ranks. Apply only during cooldown, respect the native consumption rate and clamp remaining cooldown to zero. No added internal cooldown.
- Sixty-one focused and adjacent offline tests passed across the affected paths; live confirmation remains pending.

### 0.1.60 - Typecast Iconoclast native stack publication

- Route Typecast's guaranteed second stack and third-stack roll through the ordinary Anarchy gain's native math output. Remove the separate post-callback designer-attribute write.
- Exclude the native combat counter from Typecast's writer list. Preserve third-stack chance at 10% per effective rank, the Anarchy cap, ownership checks and recursion protection.
- Forward each adjusted native output once, preventing duplicate publication on errors. Add a one-time diagnostic for the first adjusted gain.
- Fifty-nine focused and adjacent tests passed; twelve Typecast tests were rerun after tightening writer-list cleanup. In-game confirmation remains pending.

### 0.1.59 - Stability and repeated-call audit

- Protect Make It Sparkle against repeated activation requests while its native helper is awaiting publication. Keep its original bonus and status condition.
- Remove redundant HUD allocation attempts from the stable quarter-second status pass; shared one-second maintenance already handles visual recovery.
- Prevent rejected Mind Shock and Make It Sparkle activation callbacks from clearing a newer state created during native callbacks.
- Sixty-nine focused and adjacent offline tests passed. The 0.1.58 live log also confirmed a complete Helping Hand rescue sequence; this is evidence for that attempt, not exhaustive stability validation.

### 0.1.58 - Helping Hand staged native expiry

- Replace forced Deathtrap skill deactivation during rescue with expiry of the current timed instance. Let the native skill tick perform teardown, cooldown and duration-bar cleanup.
- Wait for both the skill and action to end, then request recovery on a separate tick. Confirm recovery asynchronously without repeating the revive call.
- Add bounded transition stages and diagnostic messages. Preserve the 60-second rescue cooldown and its HUD indicator. Thirty-eight focused offline tests passed; the reported live freeze still requires a retest.

### 0.1.57 - Helping Hand activation fix

- Fix the live activation error caused by reading the Actor-only bDeleteMe property from a Skill UObject. Keep actor checks on Gaige and Deathtrap; validate the managed skill using its state and a weak reference after callbacks.
- Make rescue test fixtures omit this unsupported member, reproducing the real runtime interface. Twenty focused rescue and cooldown-HUD tests passed; in-game confirmation remains pending.

### 0.1.56 - Helping Hand cooldown HUD

- Display Helping Hand's original skill icon with a native duration indicator while its 60-second rescue cooldown is active; remove it when the cooldown ends.
- Reuse the existing HUD slot allocator and visual-only helper. A full HUD never changes rescue availability or displaces other skill icons.
- Rebuild the remaining timer after internal resets or map changes without restarting the cooldown. Use the existing maintenance pass, with no new hooks or idle HUD queries.
- Sixty focused and adjacent offline tests passed. Live HUD appearance remains to be confirmed.

### 0.1.55 - Helping Hand presentation and duration cleanup

- Rename the replaced Explosive Clap skill to Helping Hand and restore its lower Rescue Cooldown line with the fixed 60-second value.
- End Deathtrap through the skill manager's active timed skill, allowing native teardown to remove the duration instance and HUD bar before recovery. Do not end only the actor.
- Preserve duplicate-trigger, ownership and cooldown guards; defer while the manager is updating. Twenty-eight focused offline tests passed; live HUD cleanup and recovery still need confirmation.

### 0.1.54 - Explosive Clap rescue

- Replace Explosive Clap's attack and passive Explosive Damage bonus with an emergency rescue. Entering Fight for Your Life with an active, living Deathtrap ends his duration, starts his normal action-skill cooldown and revives Gaige.
- Add a separate 60-second rescue cooldown. Defer native recovery until after the FFYL transition; reject duplicate triggers, invalid pets and stale travel contexts.
- Disable the native AI checks that grant the former attack. The Stare and One Two Boom retain their separate damage progression and roid inheritance.
- Thirty-one focused and adjacent offline tests passed. Live recovery and native action cooldown still require confirmation.

### 0.1.53 - Mind Shock

- Replace Shock Storm with Mind Shock. Confirmed damaging critical hits grant a stack, capped at five, and refresh a shared ten-second duration.
- Each stack grants 1.6% Critical Hit Damage per effective rank to guns and melee: +40% at 5/5 with five stacks. Class-mod ranks use the same coefficient.
- Remove the old kill-triggered nova graph and its radius/damage adjustments. Reuse the existing damage callbacks; activate the helper after the hit completes.
- Add the original skill icon and active stack count to the HUD through the existing allocator. Keep gameplay independent of HUD capacity and clean both helpers on expiry, respec and travel.
- Ninety focused and adjacent offline tests passed; live confirmation remains pending.

### 0.1.52 - Electrical Burn fire-rate buff and Wires descriptions

- Split Wires Don't Talk's combined native damage line into independent Shock Damage and Electrocute Damage previews, correctly showing their 6% and 20% per-rank coefficients.
- Raise Electrical Burn's native burn proc chance to 8% per rank, preserving its damage-based proc graph.
- Replace the extra critical-damage buff with +6% Fire Rate per rank for 10 seconds after applying Burn. Electrocute alone no longer triggers this buff. Reuse confirmed status applications, refresh behavior, class-mod handling, cleanup, performance guards and the existing HUD allocator.
- Remove the old critical helper effects and preview. Sixty-seven focused and adjacent offline tests passed; live confirmation remains pending.

### 0.1.51 - Unstoppable Force

- Replace Unstoppable Force's Movement Speed bonus with +11% Reload Speed per effective rank.
- Increase its native shield regeneration coefficient from 0.8% to 1% Maximum Shield per second per rank. Preserve its kill trigger, duration and native percentage-of-maximum-shield calculation.
- Update the upper description and signed reload preview; use existing class-mod maintenance without adding hooks. Nineteen focused and adjacent tests passed; live validation remains pending.

### 0.1.50 - Outburst damage and Deathtrap cooldown

- Increase Interspersed Outburst's individual-stack damage from 2x to 2.5x native damage. Preserve its generation guard, stack cap, chance and per-shot cost.
- Reduce Deathtrap's native base cooldown from 60 to 36 seconds through its constant resolver. Existing cooldown-rate bonuses remain applicable.
- Thirty-three focused and adjacent offline tests passed; live validation remains pending.

### 0.1.49 - Gaige and Deathtrap balance updates

- Potent as a Pony: increase Deathtrap Maximum Health to 20% per rank; preserve the 5% damage transfer per rank.
- Upshot Robot: grant Gaige 15% Gun Damage per stack and grant Gaige and Deathtrap 15% Melee Damage per stack. Preserve native duration extension and stack behavior.
- Wires Don't Talk: increase Electrocute Damage to 20% per rank; retain Shock impact damage at 6% per rank.
- Strength of Five Gorillas: increase the multiplicative damage bonus to 5% per rank and extend it to Deathtrap. Combine it once with Deathtrap's existing progression, covering his damage sources without adding new hooks or periodic checks.
- Update descriptions and previews. Fifty-six focused and adjacent offline tests passed; live validation remains pending.

### 0.1.48 - Make It Sparkle HUD indicator

- Show Make It Sparkle's original skill icon while its conditional gun-damage bonus is active, and remove the visual when the bonus ends.
- Reuse the existing HUD allocator to reserve native, registered and remapped slots. A separate visual-only helper cannot alter the damage bonus; a full HUD leaves gameplay intact and retries allocation later.
- Use the existing throttled buff synchronization for initial display and ordinary HUD maintenance for recovery. No new hooks are added. Forty-three focused and adjacent tests passed; live HUD confirmation remains pending.

### 0.1.47 - Make It Sparkle Electrocute gun bonus

- Remove the additional 40% damage vulnerability applied by Deathtrap, including its eight-second target marks and damage-pipeline handling.
- Grant Gaige +50% Gun Damage while a living hostile is electrocuted. Preserve Make It Sparkle's original elemental infusion. Electrocute from any source qualifies; several enemies do not stack the bonus.
- Track native status-application events with bounded weak references. A throttled check uses one valid enemy as a witness, removes the bonus when none remain and preserves native weapon-bonus handling. No global actor searches or additional hooks are introduced.
- Update the upper/lower descriptions. One hundred twenty focused and adjacent offline tests passed; live gameplay validation remains pending.

### 0.1.46 - Status-event performance improvements

- Avoid repeated Electrical Burn status-list snapshots after a confirmed application has already refreshed the buff to the same frame's full duration. Later frames, failed attempts and missing buffs retain their checks. Preserve More Pep duration scaling on every application.
- Return early from the shared status callback when both related skills are inactive; read each native SimpleMath behavior address at most once per invocation.
- Add a maintenance timing message only for calls taking at least 100 ms, limited to once every 30 seconds. Report the configuration, Deathtrap, class-mod and HUD sections without changing gameplay.
- Ninety-nine focused and adjacent tests passed. A live 35-second capture did not reproduce the reported rare multi-second freezes; these changes reduce confirmed redundant work but do not establish that the freeze's root cause is resolved.

### 0.1.45 - Outburst capacity and conditional Anarchy reloads

- Restore Interspersed Outburst's cap to five stacks per effective rank (25 at 5/5), retaining the shared 0.7-second generation guard and 2x individual-stack damage.
- When Discord is unavailable, partial reloads preserve Anarchy outside combat and retain native losses during combat. Observe Anarchy's own damage-activity counter instead of the general controller combat query used by the unsuccessful earlier attempt.
- Observe the manual-reload entry without blocking its outputs: Discord can still activate or deactivate in either state. Check the current native Discord rank once per reload. Keep the reload decision through the native loss chain and leave Discord/FFYL drains separate.
- Fifty-nine focused and adjacent offline tests passed. Live confirmation of all reload cases is still required.

### 0.1.44 - Outburst generation guard; native Anarchy reloads

- Revert the Anarchy protection against premature-reload losses outside combat following an unsuccessful gameplay test. Remove its hook branch, dependencies and custom description; preserve all other Anarchy adjustments.
- Interspersed Outburst now permits one native increment per 0.7 seconds for the local player, shared across skill instances and class-mod ranks. Fix the increment at one stack while retaining native stack read/write bindings. Duplicate generation chains stop at the increment; no polling or actor scans are added.
- Preserve Outburst's 2x individual-stack damage, one-stack-per-shot cost and cap of three stacks per effective rank. Forty-nine focused offline tests passed; live confirmation remains pending.

### 0.1.43 - Outburst, Death From Above and Anarchy adjustments

- Reduce Interspersed Outburst damage to 2x native individual-stack damage and its cap to 3 stacks per effective rank (15 at 5/5). Preserve the one-stack-per-shot limit, generation interval and Slag Chance.
- Increase Death From Above explosion damage from 4x to 5x and its radius from 500 to 750 units (+50%). Preserve the critical trigger, one-stack cost and five-second cooldown.
- Prevent the native premature-reload Anarchy drain outside combat. Reuse the existing SimpleMath callback and native combat check; Discord drain and Fight for Your Life losses remain separate. Add no polling or actor scans.
- Seventy-one focused and adjacent offline tests passed; verify these changes in live gameplay before release.

### 0.1.42 - One Outburst stack per weapon shot

- Simplify skill text: remove the Outburst explanation starting with ?Each stack?, its multiplier and generation interval; remove the Death From Above multiplier and cooldown from the lower description. Gameplay values are unchanged.

- Increase Interspersed Outburst's individual stack damage from 3x to 5x native damage, preserving native level/rank scaling.
- Limit consumption to one stack per weapon shot, independent of projectile count or ammunition cost. Track shot identity through nested firing functions and known child projectiles; repeated impacts cannot queue another activation for the same shot.
- Keep bounded weak-reference tracking and reuse existing damage/behavior callbacks. Add no actor scans or periodic polling. Reset tracking on teardown.
- Sixty focused and adjacent offline tests passed. Live validation with multiprojectile weapons and delayed impacts remains pending.

### 0.1.41 - Independent Outburst stack damage

- Interspersed Outburst now deals damage for one consumed stack, multiplied by three, regardless of the remaining stockpile. Preserve native level/rank damage scaling.
- Normalize the native aggregate damage by the stack count before consumption, then apply the 3x per-stack multiplier. Keep one-stack consumption, 0.7-second generation, rank-only Slag Chance, stack capacity and HUD.
- Reuse scoped damage hooks with one direct stack lookup per Outburst activation; add no hooks, scans or polling. Forty-six focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.40 - Death From Above

- Replace the airborne gun-hit trigger with Gaige critical hits, including critical melee hits. Preserve the native cooldown gate and explosion behavior.
- Multiply explosion damage by four after native level/rank damage calculation; retain the 500-unit radius and existing damage modifiers.
- Set Anarchy cost and the minimum-stack check to one at every rank. Increase the native cooldown feedback duration from two to five seconds.
- Update descriptions and reuse existing scoped damage hooks, without adding polling or hooks. Forty-four focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.39 - Shock Storm critical-kill trigger

- Restore the original critical-kill requirement for Gaige; Deathtrap kills remain unchanged.
- Keep the 660-unit radius and +50% impact/Electrocute damage, duration and pulse interval. Update the description and migrate the previous any-kill constraint back to critical kills.
- Focused and adjacent tests passed; actual performance impact remains unmeasured.

### 0.1.38 - Typecast Iconoclast

- Each confirmed ordinary +1 Anarchy gain now grants a guaranteed second stack and has a 10% chance per effective rank to grant a third. At 5/5: two stacks guaranteed, with a 50% chance of three; at 10/5 and above, three are guaranteed while capacity remains.
- Disable the previous native chance-only modifier to avoid duplicate rolls. Preserve its rank presentation for the new third-stack chance.
- Respect the existing Anarchy cap, ignore losses and bulk grants, prevent bonus recursion and cancel pending frames across resets. Use cached native writer references and the existing skill snapshot without adding polling or global scans.
- Thirty-one focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.37 - Outburst stacks and elemental passives

- Interspersed Outburst now has a maximum of 5 stacks per effective rank: 25 total at 5/5, with class-mod ranks supported. Update both the native generation limit and the rank preview. Preserve damage, 0.7-second generation, one-stack consumption and rank-only Slag Chance.
- One Two Boom also grants Gaige +15% passive Shock Damage, including Electrocute damage. Explosive Clap also grants Gaige +20% passive Explosive Damage. Preserve their original attacks and Deathtrap damage progression.
- Reuse the existing rank snapshot to update the stack limit only when needed; no new hooks or timers. Focused and adjacent tests plus directed passive checks passed; live gameplay validation remains pending.

### 0.1.36 - Discord and skill balance adjustments

- Discord: increase Fire Rate to 65% and Maximum Health regeneration to 5% per second. Add 40% Critical Hit Damage while active. Preserve Accuracy, reload toggling and the three-second Anarchy consumption interval.
- Electrical Burn: increase the temporary Critical Hit Damage bonus from 6% to 8% per effective rank (40% at 5/5), preserving its original proc, ten-second duration, renewal and HUD. Refresh retained helper definitions as well as the preview.
- With Claws: also grant 1% Weapon Swap Speed per Anarchy stack. Preserve 4% claw Melee Damage per stack, attacks, healing and stack consumption.
- Smaller, Lighter, Faster: reduce the Magazine Size penalty from 5% to 2% per rank; keep 15% Reload Speed per rank. At 4/4, the penalty is now 8%.
- Forty-three focused and adjacent tests plus directed numeric checks passed. No new hooks or Python polling. Live gameplay validation remains pending.

### 0.1.35 - Shock Storm radius and kill trigger

- Increase Shock Storm radius by a further 50%: 440 to 660 units, or three times its original 220-unit radius.
- Remove the critical-hit requirement from Gaige's native kill event. Any Gaige kill can now trigger the storm; Deathtrap's kill trigger remains unchanged.
- Preserve the existing +50% impact/Electrocute damage, rank/level scaling, duration and pulse timing. Update the description without renaming the event referenced by the native graph.
- Thirty-one focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.34 - Buck Up shield capacity

- Buck Up also grants Gaige +20% passive Shield Capacity while allocated. Add a separate lower-description stat and retain the native shield restoration display.
- Preserve Deathtrap targeting, AI priorities, shield-healing animation and original restoration behavior. Consistency and friendly-target safeguards were researched only.
- Fourteen adjacent foundation tests and focused configuration checks passed; live shield-capacity validation remains pending.

### 0.1.33 - Independent Deathtrap ability progression

- Explosive Clap, The Stare and One Two Boom now gain +40% damage at level 1, rising linearly to +300% at level 80 OP10 (effective level 90). This replaces their ordinary +15% to +150% Deathtrap progression; the two curves do not stack.
- Preserve inherited melee/roid bonuses, native attack coefficients, damage types and global level scaling. Other Deathtrap attacks retain the ordinary progression.
- Refresh the private ability factor during existing maintenance, write only on changes and restore it on reset. Twenty-six focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.32 - Interspersed Outburst

- Reduce stack generation interval to 0.7 seconds. Each native activation consumes one stack rather than clearing all stacks.
- Slag Chance is now 4% per effective rank (20% at 5/5), independent of stack count. Preserve native damage calculations, maximum stacks, gun-hit triggers and HUD feedback.
- Update the description and add a rank-aware Slag Chance display. Edit only scalar graph links; preserve opaque native variables and existing damage bindings. No new gameplay hooks or timers.
- Twenty-four focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.31 - Deathtrap ability damage inheritance

- Explosive Clap, The Stare and One Two Boom inherit Deathtrap's melee damage bonuses and native flat melee/roid contribution, alongside their existing general and elemental modifiers. One Two Boom includes the orb's impact and status damage payloads.
- Preserve original damage source classes, elements, attack multipliers, triggers, radius and timing. The separate +15% to +150% level progression continues to apply once.
- Use a private native initializer wrapper; leave shared base/melee initializers unchanged. No additional hooks, damage replay or scans per hit. Fifty-one focused and adjacent tests passed; in-game validation remains pending.

### 0.1.30 - Deathtrap damage progression

- Add a separate multiplier to Deathtrap damage: +15% at level 1, increasing linearly to +150% at level 80 OP10 (effective level 90). Preserve the native global damage curve and existing skill modifiers.
- Reuse scoped damage handling across melee, elemental, projectile and status damage sources. Validate the current pet and its owner, preserve immunities and remove temporary modifiers after each hit.
- Cache the level bonus during existing maintenance; add no new hooks or global actor scans. Sixty-one focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.29 - Make It Sparkle

- Shock Storm: double the damage radius (220 to 440 units) and increase impact and Electrocute damage by 50%, preserving native level/rank scaling and triggers.
- With Claws: increase claw Melee Damage from 0.6% to 4% per Anarchy stack. Preserve native attacks, healing and stack consumption.
- Preserve original elemental infusion. Confirmed elemental damage from Gaige's Deathtrap marks enemies for 8 seconds, refreshing on further hits without stacking.
- Marked targets take 40% more damage from their Deathtrap owner only. Allies and Deathtrap do not benefit. The bonus multiplies Strength of Five Gorillas rather than adding to it.
- Reuse existing damage hooks and cached references, with bounded target tracking and cleanup on expiry, respec or world changes. Preserve temporary Potent as a Pony diagnostics.
- Fifty-seven focused and adjacent tests passed; live gameplay validation remains pending.

### 0.1.28 - Potent as a Pony verification logs

- Live verification at 5/5 confirmed the 75%/25% split in calculated damage and actual health/shield losses. Three samples without an available Deathtrap correctly showed no redirection. Effective class-mod ranks, co-op and Deathtrap's Maximum Health bonus still require separate live validation.
- Add temporary sampled `[GaigeRebalance][PonyTransfer]` diagnostics for incoming hits while Potent as a Pony is allocated. Log effective rank, transfer percentage, original calculated damage, Gaige's remaining damage and confirmed transferred damage.
- Also measure actual health/shield pools before and after TakeDamage for Gaige and Deathtrap. Identify missing pets or unconfirmed transfers. Limit sampling to one incoming hit per second; no extra gameplay hooks or damage changes.
- Thirty-two relevant tests passed, including disabled/idle diagnostics, sampling, reset and logger failures. Gameplay measurements require the updated version to be installed.

### 0.1.27 - Potent as a Pony

- Remove Gaige's original Maximum Health bonus. Increase Deathtrap's Maximum Health bonus to 10% per effective rank (+50% at 5/5).
- Transfer 5% of damage Gaige would receive per rank to her active Deathtrap after Gaige's defenses. At 5/5, 100 damage is split into 75 for Gaige and 25 for Deathtrap. Preserve health/shield damage types and avoid applying mitigation twice.
- Validate pet ownership, world, health and damage eligibility. No transfer means no damage reduction; inactive, dead, immune or foreign pets do not provide protection. Preserve normal pet death and native damage processing.
- Use the existing extra-hit normalization utility with a borrowed pipeline and reentry protection, with no actor/skill scans per hit. Forty-seven focused and adjacent tests passed; gameplay and co-op validation pending.

### 0.1.26 - Discord

- Swap Discord (third tier, center) with With Claws (Ordered Chaos capstone), preserving occupied cells and tier unlock requirements.
- Set Discord's Anarchy consumption interval to 3 seconds per stack. Preserve its bonuses, reload toggling, native loop, visual/audio effects and With Claws gameplay.
- Disconnect only the native delay-input binding and use the fixed delay. Do not replace the native graph or its opaque variable payload. Twenty-nine focused and adjacent tests passed; gameplay confirmation pending. Restart after updating.

### 0.1.25 - The Better Half gradual ramp

- Replace the nested default-branch initializer with a direct native resolver chain. Clamp magazine fullness to 50-100%, then calculate the signed per-rank coefficient with multiplication and subtraction.
- At 5/5: full magazine gives no bonus, 75% magazine gives +25% Fire Rate, and 50% or less gives +50%. Preserve the positive stat display and native class-mod ranks.
- No additional polling, timers or combat hooks. Twenty-one focused and adjacent tests passed; in-game confirmation of the intermediate values remains pending.

### 0.1.24 - Evil Enchantress

- Replace the old status-effect damage bonus with an additional Shock hit on gun impacts during the native kill-skill window: 6% of confirmed damage per effective rank (30% at 5/5). Keep native kill activation, duration, constraints and renewal.
- Count confirmed damage to health and shields. Exclude melee, grenades, skill/status damage, friendly or foreign attacks, and hits that already killed the target. Preserve native immunity and block recursive extra hits.
- Borrow and release a native damage pipeline, normalize only that exact extra hit and avoid applying already-calculated bonuses twice. Update the main description and stat block. Sixty-three focused and adjacent tests passed; gameplay validation pending.

### 0.1.23 - The Better Half native formula fix

- Fix the real Fire Rate slowdown confirmed in a live capture. The previous ScalesBaseValue initializer applied its positive offset outside the signed coefficient, producing +2 to +3 FireInterval at 5/5 instead of a bonus.
- Replace it with a private per-rank value: zero at full magazine, a negative linear bonus above half, and -10% at half or less. Explicit conditional bounds avoid scaling or clamping the final modifier incorrectly. Keep the positive stat preview separate.
- Preserve native class-mod scaling and automatic effect updates. No extra combat hooks or Python polling. Twenty-one focused and adjacent tests passed, including the captured regression; gameplay confirmation with this fix remains pending. Restart after updating.

### 0.1.22 - Anarchy

- Reduce the base maximum from 150 to 50 Anarchy stacks and increase Gun Damage per stack from 1.75% to 5% (+250% at 50 stacks). Preshrunk Cyberpunk continues to add 10 maximum stacks per effective rank.
- Preserve the native Accuracy penalty, stack gain/loss behavior, feedback and HUD. Update the native damage parameter used by both gameplay and its stat presentation, without per-shot Python work.
- Eighteen focused and adjacent tests passed; gameplay validation pending.

### 0.1.21 - Made of Sterner Stuff HUD

- Show the original Made of Sterner Stuff icon with its current stack count (1-5) while resistance is active. Follow the existing seven-second duration and refreshes; hide on expiry, respec, death, travel or disable.
- Share the safe timed-HUD allocation with Electrical Burn. Keep visual stack count separate from effective skill rank and gameplay resistance; full HUD slots never remove the bonus.
- Fifty-two focused and adjacent tests passed; gameplay validation pending.

### 0.1.20 - Electrical Burn HUD

- Add a native timed HUD indicator using the original Electrical Burn icon while its critical-damage buff is active. Refresh the displayed duration when the buff is renewed; hide it on expiry, respec, death, travel or disable.
- Keep HUD feedback separate from gameplay. Reserve free logical and remapped slots, including registered inactive children and occupied native icons. When full, hide only this indicator and preserve the bonus.
- Reuse existing maintenance with an idle shortcut; no extra timer or per-hit HUD scan. Forty-eight focused and adjacent tests passed; gameplay validation pending.

### 0.1.19 - Electrical Burn correction

- Fix Electrical Burn remaining unconfigured when PlayerMeleeCriticalHitBonus is not loaded. Use a private resolver for the verified melee-critical controller property, preserving gun critical damage and native assets.
- Keep the original ignition effect and the +6% Critical Hit Damage per rank buff for 10 seconds after applying Electrocute or Burn. Add individual configuration confirmation to the log. Forty-two focused and adjacent tests passed; gameplay confirmation pending.

### 0.1.18 - Strength of Five Gorillas correction

- Fix configuration remaining pending when the native ReceivedSkillDamageModifier attribute asset is not loaded. Resolve the verified controller property through a private attribute and property resolver instead. Preserve loaded attributes and other mods.
- Keep +4% multiplicative damage per rank for Gaige only, with class-mod support. Add an individual configuration confirmation to the log. Twenty-seven focused and adjacent tests passed; gameplay confirmation pending.

### 0.1.17 - The Better Half correction

- Replace the FireInterval-backed preview attribute with an isolated designer value and its own context resolver. Positive UI values no longer share the weapon property used by the real effect. Preserve the magazine curve and maximum +10% Fire Rate per rank.
- Remove the previous preview row on reconfiguration; keep class-mod support and retry incomplete helper creation safely. Twenty focused and adjacent tests passed. Restart the game before retesting.

### 0.1.16 - Annoyed Android

- Fix The Better Half's stat block: show a positive maximum Fire Rate bonus of 10% per rank using an isolated display attribute. Preserve the existing magazine-dependent gameplay effect.
- Clarify optional-reference guards and temporary-state typing in Fancy Mathematics, Made of Sterner Stuff, More Pep/Electrical Burn, Smaller, Lighter, Faster and Electric Cherry. No balance, trigger or duration changes. Sixty-eight focused and adjacent checks passed.
- Add +7% Movement Speed per effective rank for Gaige (+35% at 5/5), preserving Deathtrap's original movement bonus. Add a separate Gaige stat line and update the description.
- Sixteen focused and adjacent tests passed; gameplay confirmation pending.

### 0.1.15 - Preshrunk Cyberpunk

- Reduce the maximum Anarchy stack bonus from 50 to 10 per effective rank (+50 at 5/5). Preserve native description, stat presentation and class-mod support.

### 0.1.14 - Smaller, Lighter, Faster

- Increase Reload Speed to +15% per effective rank and Magazine Size penalty to -5% per effective rank. Keep the native four-rank maximum, description, stat presentations and class-mod support.
- Sixteen focused and adjacent checks passed; in-game confirmation pending.

### 0.1.13 - Electrical Burn

- Preserve the original chance to ignite enemies through Electrocute damage.
- Applying or reapplying Electrocute or Burn to an enemy grants Gaige +6% Critical Hit Damage per effective rank for 10 seconds (+30% at 5/5). Refresh the duration without stacking; allies do not receive the bonus.
- Use a native timed bonus and share the existing status-application hooks with More Pep. Do not query enemy statuses on every damage event.
- Fifty-one focused and adjacent tests passed. Gameplay confirmation remains pending.

### 0.1.12 - Electric Cherry

- Rename Shock and AAAGGGHHH to Electric Cherry, preserving its native reload nova, radius, visuals, sound, status chance and level scaling.
- Empty-magazine reloads triple both the initial nova damage and its Electrocute damage. Partial reloads retain the original damage. Add a fixed +20% passive Reload Speed bonus.
- Use the native pre-reload ammo snapshot and a temporary scope around the existing damage behavior; do not emit extra novas. Restore formulas after application, including nesting, reset and external changes.
- Update the main description and stat block. Twenty-six focused and adjacent tests passed; gameplay confirmation pending.

### 0.1.11 - 20% Cooler

- Increase native Action Skill Cooldown Rate from 6% to 10% per effective rank (50% at 5/5). Preserve the native description, presentation and class-mod rank support.
- Four focused and adjacent checks passed; in-game confirmation pending.

### 0.1.10 - Strength of Five Gorillas

- Remove the old Gaige/Deathtrap melee bonuses. Gaige now deals +4% damage per effective rank through a separate multiplier (1.20x at 5/5). Deathtrap is excluded.
- Cover bullet, grenade, melee, rocket, status-effect and skill damage using a source-specific received-damage scope. Preserve existing coefficients, immunity and other modifiers.
- Update the native description and stat. Reuse bounded modifier/source caches; do not scan skills per hit.
- Twenty-five focused and adjacent tests passed, including nested foreign hits, partial native failures and reset during callbacks. Gameplay confirmation remains pending.

### 0.1.9 - More Pep

- Add +40% Electrocute duration per effective rank to effects applied by Gaige. At 5/5, duration is increased by 200% (3x normal). Preserve all original status chance bonuses.
- Add Electrocute Duration to the skill stat block and update the main description.
- Scope the native duration formula to each eligible shock application and restore it afterward, including nested applications, reset and failure cleanup. Other elements, infinite effects and effects from other authors retain their normal duration.
- Twenty-five focused and adjacent tests passed. Gameplay and co-op validation remain pending; no package generated or installed.

### 0.1.8 - Upshot Robot and Sharing is Caring

- Swap Upshot Robot (third tier, center) with Sharing is Caring (capstone) in Best Friends Forever. Preserve occupied cells, other skills and tier unlock requirements.
- Each native Upshot Robot stack also grants Gaige +10% Gun Damage. Preserve existing melee bonuses, kill triggers, Deathtrap duration extension, HUD counter and native expiration. Sharing is Caring retains its original effect.
- Update the description and add Gun Damage per Stack to the stat block. No new combat hooks or timers.
- Seven focused and adjacent checks passed, including borrowed native tier preservation. Restart with the updated mod before checking the live skill tree; gameplay confirmation remains pending.

### 0.1.7 - Made of Sterner Stuff

- Replace all previous effects with temporary native Damage Resistance after taking damage: 3% per effective rank per stack, up to five stacks (75% at 5/5). New damaging hits refresh the shared 7-second duration.
- Count actual health or shield damage. Remove the old passive player/Deathtrap resistance and Deathtrap melee bonuses.
- Reuse one timed native helper, update its grade only when stacks/rank change and reconcile class-mod changes through the existing maintenance snapshot. Clear temporary bonuses on travel, death, respec and disable.
- Twenty-five focused and adjacent tests passed, including delayed helper publication and callback invalidation. Gameplay confirmation remains pending. No new HUD indicator in this change.

### 0.1.6 - The Better Half

- Replace the half-empty activation threshold with a continuous Fire Rate bonus: zero at a full magazine, reaching +10% per rank at half a magazine and remaining capped below half.
- Preserve native rank scaling and show the maximum Fire Rate bonus in the skill stat. Use a private native initializer without adding polling or firing hooks.
- Six focused and adjacent checks passed. In-game confirmation remains pending.

### 0.1.5 - Fancy Mathematics

- Base both native shield recharge bonuses on remaining shields instead of remaining health: lower shields grant greater bonuses. Preserve the original coefficients, rank scaling and stat presentations.
- Update the main description. No new polling or gameplay hooks. Five focused and adjacent checks passed; in-game confirmation pending.

### 0.1.4 - Cooking Up Trouble

- Replace full-magazine passive regeneration with 8% Maximum Health restored per effective rank after a completed reload (40% at 5/5).
- Remove the old full-magazine condition and persistent HUD indicator; update the native skill description and rank-scaled stat.
- Ignore cancelled reloads, attempts without ammo transfer, foreign weapons and invalid/departing contexts. Healing cannot exceed maximum health or revive a dead character.
- Twenty-one focused and adjacent tests passed. In-game confirmation remains pending.

### 0.1.3 - Wires Don't Talk

- Increase both Shock Damage and Electrocute Damage to 6% per effective rank, preserving native description, presentation and class-mod ranks.
- Five focused and adjacent checks passed; in-game confirmation pending.

### 0.1.2 - Myelin

- Increase Shield Capacity to 6% per effective rank.
- Set resistance to 5% per effective rank for shock, corrosive and incendiary impact and status damage.
- Use Elemental Resistance in the description and native resistance stat presentation. Preserve class-mod ranks, native constraints and icon.
- Retry unloaded dependencies through the existing maintenance interval; avoid stable effect rewrites.
- Twenty focused and adjacent tests passed. In-game validation remains pending; no package generated or installed.

### 0.1.1 - Class-mod foundation

- Add an opt-in registry for future skill changes and native effective-rank caching.
- Refresh registered effects after rank or class-mod changes without rewriting stable effects repeatedly.
- Invalidate contexts on travel, character changes and disable; revalidate weak references after native callbacks.
- Keep maintenance idle with no registered skills. No skills or Deathtrap behaviors changed.
- Pass 14 focused offline tests. In-game and co-op validation remain pending. No package generated or installed.

### 0.1.0 - Development foundation

- Add the independent GaigeRebalance module and Mod Manager metadata.
- Add README, changelog, development notes and the project's personal-use, permission-required license.
- No skill, Deathtrap, equipment, loot or other gameplay changes in this version.
- No package generated or installed; in-game loading and co-op remain untested.
