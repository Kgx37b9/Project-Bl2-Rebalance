"""Independent Gaige skill adjustments with scoped native class-mod rank maintenance."""
from __future__ import annotations

import copy
import math
import random
from collections import deque
import time
from typing import Any, cast

import unrealsdk  # pyright: ignore[reportMissingModuleSource]
from mods_base import ObjectFlags, build_mod, get_pc, hook
from unrealsdk.hooks import Block, Type  # pyright: ignore[reportMissingModuleSource]
from unrealsdk.unreal import WeakPointer  # pyright: ignore[reportMissingModuleSource]


GAIGE_CLASS = "GD_Tulip_Mechromancer.Character.CharClass_Mechromancer"
ANARCHIST_NAME = "ClassMod_Mechromancer_Legendary_Anarchist"
LEGENDARY_ANARCHIST = "GD_Lobelia_ClassMods.A_Item_Mechromancer." + ANARCHIST_NAME
MECHROMANCER_NAME = "ClassMod_Mechromancer_Z_LegendaryMechro"
LEGENDARY_MECHROMANCER = "GD_Tulip_ClassMods.A_Item_Mechromancer." + MECHROMANCER_NAME
GAIGE_GRADE_ATTRIBUTES = "GD_Tulip_Mechromancer_Skills.SkillGradeModifiers."
GAIGE_COM_PRESENTATIONS = "GD_Tulip_ClassMods.Att_Presentations.AttrPresent_"
_configured_class_mods: set[str] = set()
MYELIN = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.Myelin"
MYELIN_SHIELD = "D_Attributes.ShieldResourcePool.ShieldMaxValue"
MYELIN_RESISTANCES = tuple("D_Attributes.DamageTypeModifers." + element + kind + "DamageModifier"
                          for element in ("Shock", "Corrosive", "Incendiary")
                          for kind in ("Impact", "StatusEffect"))
_myelin_pending = True
WIRES_DONT_TALK = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.WiresDontTalk"
WIRES_ATTRIBUTES = ("D_Attributes.DamageTypeModifers.InstigatedShockDamageModifier",
                    "D_Attributes.DamageTypeModifers.InstigatedShockStatusDamageModifier")
_wires_pending = True
_wires_definition_ref: Any = None
_wires_expected: Any = None
COOKING_UP_TROUBLE = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.CookingUpTrouble"
COOKING_HEAL_PER_RANK = .06
_cooking_pending = True
_cooking_definition_ref: Any = None
_cooking_reload_frames: list[Any] = []
FANCY_MATHEMATICS = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.FancyMathematics"
FANCY_SHIELD_PERCENT = "D_Attributes.ShieldResourcePool.ShieldCurrentPercentOfMaxValue"
FANCY_FORMULAS = tuple("GD_Tulip_Mechromancer_Skills.Misc.Init_FancyMathematics_" + name
                       for name in ("ShieldDelayFormula", "ShieldRechargeRateFormula"))
_fancy_pending = True
THE_BETTER_HALF = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.TheBetterHalf"
BETTER_CLIP_PERCENT = "GD_Tulip_Mechromancer_Skills.Misc.Att_TheBetterHalf_ClipPercentFull"
_better_pending = True
MADE_OF_STERNER_STUFF = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.MadeOfSternerStuff"
STERNER_RESISTANCE_PER_RANK_PER_STACK = .024
STERNER_DURATION = 10.
STERNER_RESISTANCES = tuple("D_Attributes.DamageTypeModifers." + name for name in (
    "NormalImpactDamageModifier", "ExplosiveImpactDamageModifier", "CorrosiveImpactDamageModifier",
    "CorrosiveStatusEffectDamageModifier", "IncendiaryImpactDamageModifier", "IncendiaryStatusEffectDamageModifier",
    "ShockImpactDamageModifier", "ShockStatusEffectDamageModifier", "AmpImpactDamageModifier"))
_sterner_pending = True
_sterner_main_ref: Any = None
_sterner_source_ref: Any = None
_sterner_helper_ref: Any = None
_sterner_state: dict[str, Any] | None = None
_sterner_damage_frames: list[Any] = []
UPSHOT_ROBOT = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.UpshotRobot"
SHARING_IS_CARING = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.SharingIsCaring"
BEST_FRIENDS_BRANCH = "GD_Tulip_Mechromancer_Skills.SkillTrees.Branch_BestFriendsForever"
_upshot_pending = True
MORE_PEP = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.MorePep"
_pep_pending = True
_pep_source_ref: Any = None
_pep_definition_address = 0
_pep_shock_type: int | None = None
_pep_enemy_opinion: int | None = None
_pep_frames: list[Any] = []
FIVE_GORILLAS = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.StrengthOfFiveGorillas"
GORILLA_FIELDS = tuple("Received" + name + "DamageModifier" for name in
                      ("Bullet", "Grenade", "Melee", "Rocket", "StatusEffect", "Skill"))
GORILLA_SOURCES = dict(zip(("WillowDmgSource_" + name for name in
                           ("Bullet", "Grenade", "Melee", "Rocket", "StatusEffect", "Skill")), GORILLA_FIELDS))
_gorilla_pending = True
_gorilla_source_ref: Any = None
_gorilla_owner_id = 0
_gorilla_definition_id = 0
_gorilla_attributes: dict[str, Any] = {}
_gorilla_modifiers: dict[tuple[int, str], Any] = {}
_gorilla_source_cache: dict[str, tuple[str, ...]] = {}
_gorilla_frames: list[Any] = []
TWENTY_PERCENT_COOLER = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.20PercentCooler"
COOLER_ATTRIBUTE = "D_Attributes.ActiveSkillCooldownResource.ActiveSkillCooldownConsumptionRate"
_cooler_pending = True
_cooler_source_ref: Any = None
_cooler_definition_id = 0
_cooler_writing = False
COOLER_SECONDS_PER_RANK = .4
UNSTOPPABLE_FORCE = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.UnstoppableForce"
_unstoppable_pending = True
SMALLER_LIGHTER_FASTER = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.SmallerLighterFaster"
SMALLER_ATTRIBUTES = {"D_Attributes.Weapon.WeaponReloadSpeed": -.10,
                      "D_Attributes.Weapon.WeaponClipSize": -.02}
_smaller_pending = True
PRESHRUNK_CYBERPUNK = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.PreshrunkCyberpunk"
ANARCHY_STACK_CAP = "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_StackCap"
_preshrunk_pending = True
ANARCHY = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.Anarchy"
_anarchy_combat_writers: dict[int, float] = {}
_anarchy_reload_address = 0
_anarchy_loss_address = 0
_anarchy_discord_ref: Any = None
_anarchy_combat_state: Any = None
_anarchy_reload_state: Any = None
ANARCHY_GUN_DAMAGE_PER_STACK = .02
DFA_ANARCHY_BONUS_PER_RANK = .10
DISCORD_CRITICAL_BONUS = .40
ANARCHY_DAMAGE = "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_GunDamagePerStack"
_anarchy_pending = True
ANNOYED_ANDROID = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.AnnoyedAndroid"
ANDROID_FOOT_SPEED = "D_Attributes.GameplayAttributes.FootSpeed"
WEAPON_SWAP_ATTRIBUTE = "D_Attributes.Weapon.WeaponSwapTimeMultiplier"
ANARCHY_STACK_ATTRIBUTE = "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_NumberOfStacks"
ANDROID_SWAP_PER_RANK = .002
_android_pending = True
_android_helper_ref: Any = None
_android_source_ref: Any = None
_android_definition_id = 0
_android_state: Any = None
_android_hud_active = False
_android_reconcile = True
_android_reload_frames: list[Any] = []
ELECTRIC_CHERRY = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.ShockAndAAAGGGHHH"
CHERRY_NOVA = ELECTRIC_CHERRY + ":BehaviorProviderDefinition_0.Behavior_CauseDamage_4"
CHERRY_RADIUS = 1200.
CHERRY_DAMAGE_MULTIPLIER = 2.5
_cherry_pending = True
_cherry_source_ref: Any = None
_cherry_address = 0
_cherry_frames: list[Any] = []
ELECTRICAL_BURN = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.ElectricalBurn"
BURN_GUN_DAMAGE_PER_RANK = .02
BURN_BUFF_DURATION = 8.
BURN_STACK_CAP = 10
_burn_status_frames: list[Any] = []
_burn_status_ledger: dict[Any, Any] = {}
_burn_next_status_check = 0.
DISCORD_CRITICAL_ATTRIBUTE = "D_Attributes.GameplayAttributes.PlayerCriticalHitBonus"
_burn_pending = True
_burn_source_ref: Any = None
_burn_definition_id = 0
_burn_helper_ref: Any = None
_burn_state: dict[str, Any] | None = None
_burn_hud_active = False
_sterner_hud_active = False
_sparkle_hud_active = False
DISCORD = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.Discord"
WITH_CLAWS = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.WithClaws"
CLAWS_MELEE_PER_STACK = "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_MeleeDamagePerStack"
_claws_pending = True
_claws_definition_ref: Any = None
_claws_ffyl_delay_id = 0
_claws_ffyl_frames: list[Any] = []
SHOCK_STORM = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.ShockStorm"
_storm_pending = True
_mind_source_ref: Any = None
_mind_helper_ref: Any = None
_mind_state: Any = None
_mind_frames: list[Any] = []
_mind_definition_id = 0
_mind_hud_active = False
DEATH_FROM_ABOVE = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.DeathFromAbove"
_dfa_pending = True

_deathtrap_pending = True
_deathtrap_owner_ref: Any = None
_deathtrap_bonus = 0.
_deathtrap_ability_init_ref: Any = None
_deathtrap_attacks_pending = True
OUTBURST = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.InterspersedOutburst"
OUTBURST_PROVIDER = OUTBURST + ":BehaviorProviderDefinition_0"
OUTBURST_DAMAGE_INIT = "GD_Tulip_Mechromancer_Skills.Misc.Init_InterspersedOutburst_DamageCalc"
OUTBURST_NATIVE_STACK_SCALE = 3.2
_outburst_pending = True
_outburst_cap_ref: Any = None
_outburst_damage_address = 0
_outburst_stacks_ref: Any = None
_outburst_amp_ref: Any = None
_outburst_source_ref: Any = None
_outburst_queue_address = 0
_outburst_generation_address = 0
_outburst_compare_address = 0
_outburst_consume_address = 0
_outburst_particle_address = 0
_outburst_definition_id = 0
_outburst_runtime: Any = None
_outburst_native_nodes: dict[str, Any] = {}
_outburst_visual_frames: list[bool] = []
_outburst_visual_emitter: Any = None
_outburst_visual_next = 0.
_outburst_visual_unobserved_until = 0.
_outburst_status_frames: list[Any] = []
_outburst_status_ledger: dict[Any, Any] = {}
_outburst_status_pending: Any = None
_outburst_status_shock = 0
OUTBURST_INITIAL_DELAY = 1.8
OUTBURST_GENERATION_INTERVAL = .85
OUTBURST_SLAG_CHANCE_PER_RANK = .04
OUTBURST_STATUS_COOLDOWN = .5
OUTBURST_VISUAL_INTERVAL = 1.
OUTBURST_VISUAL_FALLBACK = 8.
OUTBURST_PROC_TIMEOUT = .5
OUTBURST_LIGHT_IMPACT_WINDOW = .5
OUTBURST_PARTICLE_PATH = "FX_Tulip_CHAR_Mechromancer.Particles.Part_InterspersedOutburst"
OUTBURST_SLAG_DAMAGE_MULTIPLIER = 2.
OUTBURST_AMP_PER_RANK = .25
OUTBURST_STACK_CAP = 10
_outburst_fire_frames: list[Any] = []
_outburst_hit_frames: list[Any] = []
_outburst_bullet_frames: list[Any] = []
_outburst_weapon_shots: dict[int, Any] = {}
_outburst_projectile_shots: dict[int, Any] = {}
THE_STARE = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.TheStare"
STATUS_CHANCE_ATTRIBUTES = tuple("D_Attributes.StatusEffectModifiers.Instigated" + element + "StatusChanceModifier"
                                 for element in ("Shock", "Incendiary", "Corrosive", "Amp"))
STARE_STATUS_CHANCE = .25
STARE_OLD_DOT_ATTRIBUTE = "D_Attributes.DamageSourceModifiers.InstigatedStatusEffectDamageModifier"
MIND_SHOCK_CHANCE_PER_RANK = .08
MIND_SHOCK_CHANCE_ATTRIBUTE = "D_Attributes.StatusEffectModifiers.InstigatedShockStatusChanceModifier"
_mind_shock_queue: list[dict[str, Any]] = []
_mind_projectiles: dict[int, tuple[Any, float]] = {}
_elemental_passives_pending = True
TYPECAST = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.TypecastIconoclast"
RATIONAL_ANARCHIST = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.RationalAnarchist"
TYPECAST_CHANCE = "GD_Tulip_Mechromancer_Skills.Misc.Att_TypecastIconoclast_ChanceOfStack"
_typecast_pending = True
_typecast_definition_id = 0
_typecast_source_ref: Any = None
_typecast_stack_ref: Any = None
_typecast_cap_ref: Any = None
_typecast_rational_ref: Any = None
_typecast_writers: set[int] = set()
_typecast_frames: list[Any] = []
_typecast_adding = False
BUCK_UP = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.BuckUp"
_buck_pending = True
BUCK_RESTORE_FRACTION = .35
BUCK_COOLDOWN = 25.
_buck_definition_ref: Any = None
_buck_armed: Any = None
_buck_cooldowns: dict[int, Any] = {}
_buck_hud_active = False
_buck_hud_owner_ref: Any = None
ROBOT_RAMPAGE = "GD_Tulip_Mechromancer_Skills.EmbraceChaos.RobotRampage"
_robot_pending = True
_robot_definition_ref: Any = None
_robot_anarchy_ref: Any = None
_robot_summon_pending: Any = None
_robot_summon_seen: Any = None

DEATHTRAP_MELEE_INIT = "GD_Tulip_DeathTrap.Balance.Init_DeathtrapMeleeDamage"
DEATHTRAP_BASE_INIT = "GD_Tulip_DeathTrap.Balance.Init_DeathtrapNonWeaponDamage"
EXPLOSIVE_CLAP = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.ExplosiveClap"
HELPING_HAND_COOLDOWN = 90.
HELPING_HAND_HEALTH_PER_SECOND = .02
_clap_regen_sample: tuple[tuple[int, int, int], int, float] | None = None
GORILLA_DAMAGE_PER_RANK = .04
_clap_pending = True
_clap_definition_ref: Any = None
_clap_armed: Any = None
_clap_cooldowns: dict[int, Any] = {}
_clap_hud_active = False
_clap_hud_owner_ref: Any = None
DEATHTRAP_STARE = "GD_Tulip_DeathTrap.Anims.Anim_DeathTrap_LaserStare:BehaviorProviderDefinition_0.Behavior_FireBeam_2"
DEATHTRAP_BOOM = "GD_Tulip_DeathTrap.Anims.Anim_DeathTrap_Shockball:BehaviorProviderDefinition_0.Behavior_AIThrowProjectileAtTarget_11"
ORDERED_CHAOS_BRANCH = "GD_Tulip_Mechromancer_Skills.SkillTrees.Branch_EmbracingChaos"
DISCORD_PROVIDER = ANARCHY + ":BehaviorProviderDefinition_0"
DISCORD_DECAY_DELAY = DISCORD_PROVIDER + ".Behavior_Delay_489"
_discord_pending = True
_discord_bonuses_pending = True
MAKE_IT_SPARKLE = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.MakeItSparkle"
SPARKLE_DAMAGE = .25
SPARKLE_ELEMENTAL_AMP = .20
_sparkle_elemental_types: frozenset[int] = frozenset()
SPARKLE_ELEMENTAL_ATTRIBUTES = tuple("D_Attributes.DamageTypeModifers." + name for name in (
    "InstigatedAmpDamageModifier", "InstigatedIncindiaryDamageModifier",
    "InstigatedIncendiaryStatusDamageModifier", "InstigatedShockDamageModifier",
    "InstigatedShockStatusDamageModifier", "InstigatedCorrosiveDamageModifier",
    "InstigatedCorrosiveStatusDamageModifier", "InstigatedExplosiveDamageModifier"))
_sparkle_hit_cache: dict[tuple[int, int], Any] = {}
_sparkle_pending = True
_sparkle_source_ref: Any = None
_sparkle_definition_id = 0
_sparkle_shock_type = -1
_sparkle_targets: dict[tuple[int, int], Any] = {}
_sparkle_buff: Any = None
_sparkle_next_sync = 0.
POTENT_PONY = "GD_Tulip_Mechromancer_Skills.BestFriendsForever.PotentAsAPony"
PONY_DAMAGE_PER_RANK = .04
_pony_pending = True
_pony_source_ref: Any = None
_pony_definition_id = 0
_pony_skill_source: Any = None
_pony_frames: list[dict[str, Any]] = []
_pony_transfers: list[dict[str, Any]] = []
EVIL_ENCHANTRESS = "GD_Tulip_Mechromancer_Skills.LittleBigTrouble.EvilEnchantress"
EE_SHOCK_DAMAGE_PER_RANK = .05
_ee_pending = True
_ee_source_ref: Any = None
_ee_definition_id = 0
_ee_shock: Any = None
_ee_gun_sources: tuple[Any, ...] = ()
_ee_skill_source: Any = None
_ee_hits: list[Any] = []
_ee_pending_hits: Any = deque(maxlen=256)
# A synthetic lethal hit can stall this bike's scripted death/explosion sequence.
EE_MOTOR_MAMA_BIKE = "GD_Iris_MotorMama.Character.CharClass_Iris_MotorMamaBike"

_ee_scopes: list[dict[str, Any]] = []
# Register only definitions actually edited by this module. Empty means no gameplay work.
TUNED_SKILLS: set[str] = set()
REFRESH_INTERVAL = 1.
_owner: tuple[int, int, int] | None = None
_next_refresh = 0.
_maintenance_slow_next = 0.
_signatures: dict[int, tuple[int, int, int, int]] = {}
_effective_ranks: dict[str, int] = {}
_reported: set[str] = set()


def _path(obj: Any) -> str | None:
    return str(obj._path_name()) if obj is not None else None


def _reset() -> None:
    global _claws_definition_ref, _claws_ffyl_delay_id
    for frame in reversed(_claws_ffyl_frames):
        _restore_claws_ffyl_delay(frame)
    for i in range(len(_claws_ffyl_frames)):
        _claws_ffyl_frames[i] = None
    _claws_definition_ref, _claws_ffyl_delay_id = None, 0
    global _android_helper_ref, _android_source_ref, _android_definition_id, _android_state, _android_reconcile, _android_hud_active
    _android_helper_ref = _android_source_ref = _android_state = None
    _android_hud_active = False
    _android_definition_id, _android_reconcile = 0, True
    for i in range(len(_android_reload_frames)):
        _android_reload_frames[i] = None
    global _robot_pending, _robot_definition_ref, _robot_anarchy_ref, _robot_summon_pending, _robot_summon_seen
    _robot_pending = True
    _robot_definition_ref = _robot_anarchy_ref = None
    _robot_summon_pending = _robot_summon_seen = None
    global _wires_definition_ref, _wires_expected
    _wires_definition_ref, _wires_expected = None, None
    _cleanup_buck_hud()
    _cleanup_clap_hud()
    global _clap_pending, _clap_definition_ref, _clap_armed, _clap_regen_sample
    _clap_regen_sample = None
    _clap_pending, _clap_definition_ref, _clap_armed = True, None, None
    global _anarchy_reload_address, _anarchy_loss_address, _anarchy_discord_ref
    global _anarchy_combat_state, _anarchy_reload_state
    _anarchy_combat_writers.clear()
    _anarchy_reload_address, _anarchy_loss_address = 0, 0
    _anarchy_discord_ref = _anarchy_combat_state = _anarchy_reload_state = None
    global _outburst_status_pending
    _outburst_status_pending = None
    _outburst_status_ledger.clear()
    for i in range(len(_outburst_status_frames)):
        _outburst_status_frames[i] = None
    global _outburst_generation_address
    _outburst_generation_address = 0
    global _outburst_compare_address, _outburst_consume_address, _outburst_particle_address, _outburst_definition_id, _outburst_runtime
    _outburst_compare_address = _outburst_consume_address = _outburst_particle_address = _outburst_definition_id = 0
    _outburst_runtime = None
    _outburst_visual_frames[:] = [False] * len(_outburst_visual_frames)
    global _outburst_source_ref, _outburst_queue_address
    _outburst_source_ref, _outburst_queue_address = None, 0
    _outburst_weapon_shots.clear()
    _outburst_projectile_shots.clear()
    for frame in reversed(_outburst_fire_frames):
        if frame is not None:
            _remove_outburst_amp(frame)
    for frames in (_outburst_fire_frames, _outburst_hit_frames, _outburst_bullet_frames):
        for index in range(len(frames)):
            if frames[index] is not None and 'token' in frames[index]:
                frames[index]['token']['valid'] = False
            frames[index] = None
    global _outburst_damage_address, _outburst_stacks_ref, _outburst_amp_ref
    _outburst_damage_address, _outburst_stacks_ref, _outburst_amp_ref = 0, None, None
    global _dfa_pending
    _dfa_pending = True
    global _typecast_pending, _typecast_definition_id, _typecast_source_ref, _typecast_stack_ref, _typecast_cap_ref, _typecast_rational_ref
    _typecast_pending, _typecast_definition_id = True, 0
    _typecast_source_ref = _typecast_stack_ref = _typecast_cap_ref = None
    _typecast_rational_ref = None
    _typecast_writers.clear()
    for index in range(len(_typecast_frames)):
        _typecast_frames[index] = None
    global _elemental_passives_pending, _outburst_cap_ref
    _elemental_passives_pending, _outburst_cap_ref = True, None
    _mind_shock_queue.clear()
    _mind_projectiles.clear()
    global _discord_bonuses_pending
    _discord_bonuses_pending = True
    global _buck_pending, _buck_definition_ref, _buck_armed
    _buck_pending, _buck_definition_ref, _buck_armed = True, None, None
    global _deathtrap_ability_init_ref
    try:
        _set_deathtrap_ability_scale(1.)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _gorilla_error(exc)
    _deathtrap_ability_init_ref = None
    global _outburst_pending
    _outburst_pending = True
    global _deathtrap_attacks_pending
    _deathtrap_attacks_pending = True
    global _deathtrap_pending, _deathtrap_owner_ref, _deathtrap_bonus
    _deathtrap_pending, _deathtrap_owner_ref, _deathtrap_bonus = True, None, 0.
    global _storm_pending, _mind_source_ref, _mind_helper_ref, _mind_state, _mind_definition_id, _mind_hud_active
    _cleanup_mind()
    _storm_pending, _mind_source_ref, _mind_helper_ref, _mind_state, _mind_definition_id, _mind_hud_active = True, None, None, None, 0, False
    for i in range(len(_mind_frames)):
        _mind_frames[i] = None
    global _claws_pending
    _claws_pending = True
    global _owner, _next_refresh, _myelin_pending, _wires_pending, _cooking_pending, _cooking_definition_ref, _fancy_pending, _better_pending
    global _sterner_pending, _sterner_main_ref, _sterner_helper_ref, _sterner_state, _sterner_source_ref
    global _upshot_pending
    global _pep_pending, _pep_source_ref, _pep_shock_type, _pep_enemy_opinion, _pep_definition_address
    global _gorilla_pending, _gorilla_source_ref, _gorilla_owner_id, _gorilla_definition_id
    global _cooler_pending, _smaller_pending, _preshrunk_pending, _android_pending, _anarchy_pending
    global _cherry_pending, _cherry_source_ref, _cherry_address
    global _burn_pending, _burn_source_ref, _burn_definition_id, _burn_helper_ref, _burn_state
    _burn_status_frames.clear()
    _burn_status_ledger.clear()
    _burn_pending, _burn_source_ref, _burn_definition_id = True, None, 0
    _burn_helper_ref, _burn_state = None, None
    global _burn_next_status_check
    _burn_next_status_check = 0.
    _cleanup_cherry_scopes()
    _cherry_pending, _cherry_source_ref, _cherry_address = True, None, 0
    global _cooler_source_ref, _cooler_definition_id
    _cooler_source_ref, _cooler_definition_id = None, 0
    _cooler_pending = True
    global _unstoppable_pending
    _unstoppable_pending = True
    _smaller_pending = True
    _preshrunk_pending = True
    _anarchy_pending = True
    _android_pending = True
    _cleanup_gorilla_scopes()
    _gorilla_pending, _gorilla_source_ref, _gorilla_owner_id, _gorilla_definition_id = True, None, 0, 0
    _gorilla_source_cache.clear()
    _cleanup_pep_scopes()
    _pep_pending, _pep_source_ref, _pep_shock_type, _pep_enemy_opinion = True, None, None, None
    _pep_definition_address = 0
    global _ee_pending, _ee_source_ref, _ee_definition_id, _discord_pending
    global _pony_pending, _pony_source_ref, _pony_definition_id
    global _sparkle_pending, _sparkle_source_ref, _sparkle_definition_id, _sparkle_next_sync
    global _sparkle_hud_active
    _cleanup_sparkle_buff()
    _sparkle_hud_active = False
    _sparkle_targets.clear()
    _sparkle_hit_cache.clear()
    _sparkle_next_sync = 0.
    _ee_pending, _ee_source_ref, _ee_definition_id = True, None, 0
    _discord_pending = True
    _pony_pending, _pony_source_ref, _pony_definition_id = True, None, 0
    _sparkle_pending, _sparkle_source_ref, _sparkle_definition_id = True, None, 0
    for scope in (*_pony_frames, *_pony_transfers):
        scope['cancelled'] = True
    _ee_pending_hits.clear()
    for index in range(len(_ee_hits)):
        _ee_hits[index] = None
    for scope in _ee_scopes:
        scope['cancelled'] = True
    _owner, _next_refresh = None, 0.
    _myelin_pending = True
    _wires_pending = True
    _cooking_pending, _cooking_definition_ref = True, None
    _fancy_pending = True
    _better_pending = True
    _sterner_pending, _sterner_main_ref, _sterner_helper_ref, _sterner_state = True, None, None, None
    _sterner_source_ref = None
    _upshot_pending = True
    for index in range(len(_sterner_damage_frames)):
        _sterner_damage_frames[index] = None
    for index in range(len(_cooking_reload_frames)):
        _cooking_reload_frames[index] = None
    _signatures.clear()
    _effective_ranks.clear()


def register_tuned_skill(path: str) -> None:
    """Future patches opt in after editing a Gaige definition; never scan every skill by default."""
    if not path.startswith("GD_Tulip_Mechromancer_Skills."):
        raise ValueError("Only Gaige skill definitions may be registered")
    if path not in TUNED_SKILLS:
        TUNED_SKILLS.add(path)
        _reset()


def _find(kind: str, path: str) -> Any | None:
    try:
        return unrealsdk.find_object(kind, path)
    except ValueError:
        return None


def _write_class_mod_tables(definition: Any, name: str, tables: tuple[tuple[str, list[Any], list[Any]], ...]) -> None:
    changed = []
    try:
        for field, before, after in tables:
            if len(before) != len(after) or any(old is not new for old, new in zip(before, after)):
                setattr(definition, field, after)
                changed.append((field, before))
    except (AttributeError, TypeError, ValueError, RuntimeError):
        for field, before in reversed(changed):
            setattr(definition, field, before)
        raise
    if changed:
        unrealsdk.logging.info("[GaigeRebalance] " + name + " configured")


def _configure_legendary_anarchist(definition: Any) -> bool:
    lobelia = "GD_Lobelia_ClassMods.SkillGradeModifiers.Lobelia_"
    skill_swaps = (
        ("Skill1", (lobelia + "StrengthOfFiveGorillas", GAIGE_GRADE_ATTRIBUTES + "AnnoyedAndroid"),
         "PreshrunkCyberpunk", "PreShrunkCyberPunk"),
        ("Skill2", (lobelia + "Myelin",), "DeathFromAbove", "DeathFromAbove"),
    )
    effects = list(definition.AttributeSlotEffects)
    presentations = list(definition.CustomPresentations)
    skill_edits = {}
    for slot, old_paths, name, presentation_name in skill_swaps:
        slots = [i for i, row in enumerate(effects) if str(row.SlotName) == slot
                 and _path(row.AttributeToModify) in (*old_paths, GAIGE_GRADE_ATTRIBUTES + name)]
        if len(slots) != 1:
            raise ValueError("Unexpected Legendary Anarchist slot for " + name)
        attribute = _find("InventoryAttributeDefinition", GAIGE_GRADE_ATTRIBUTES + name)
        presentation = _find("AttributePresentationDefinition", GAIGE_COM_PRESENTATIONS + presentation_name)
        if attribute is None or presentation is None:
            return False
        skill_edits[slots[0]] = (attribute, presentation)

    new_effects = effects.copy()
    new_presentations = [stat for stat in presentations if _path(stat) != GAIGE_COM_PRESENTATIONS + "AnnoyedAndroid"]
    for index, (attribute, presentation) in skill_edits.items():
        if effects[index].AttributeToModify != attribute:
            row = copy.copy(effects[index])
            row.AttributeToModify = attribute
            new_effects[index] = row
        if presentation not in new_presentations:
            new_presentations.append(presentation)
    _write_class_mod_tables(definition, "Legendary Anarchist", (
        ("CustomPresentations", presentations, new_presentations),
        ("AttributeSlotEffects", effects, new_effects),
    ))
    return True


def _configure_legendary_mechromancer(definition: Any) -> bool:
    effects = list(definition.AttributeSlotEffects)
    presentations = list(definition.CustomPresentations)
    mind_shock = GAIGE_GRADE_ATTRIBUTES + "ShockStorm"
    slots = [i for i, row in enumerate(effects) if str(row.SlotName) == "Skill1"
             and _path(row.AttributeToModify) in (GAIGE_GRADE_ATTRIBUTES + "MorePep", mind_shock)]
    if len(slots) != 1:
        raise ValueError("Unexpected Legendary Mechromancer slot for Mind Shock")
    skill_index = slots[0]
    skill_attribute = _find("InventoryAttributeDefinition", mind_shock)
    template = _find("AttributePresentationDefinition", GAIGE_COM_PRESENTATIONS + "ShockStorm")
    if skill_attribute is None or template is None:
        return False

    presentation_name = "GR_MindShockSkill"
    presentation = _find("AttributePresentationDefinition", LEGENDARY_MECHROMANCER + ":" + presentation_name)
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, presentation_name,
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if presentation is None:
        return False
    if presentation.Description != "Mind Shock Skill":
        presentation.Description = "Mind Shock Skill"

    new_effects = effects.copy()
    if effects[skill_index].AttributeToModify != skill_attribute:
        skill = copy.copy(effects[skill_index])
        skill.AttributeToModify = skill_attribute
        new_effects[skill_index] = skill

    new_presentations = presentations.copy()
    if presentation not in new_presentations:
        new_presentations.append(presentation)
    _write_class_mod_tables(definition, "Legendary Mechromancer", (
        ("CustomPresentations", presentations, new_presentations),
        ("AttributeSlotEffects", effects, new_effects),
    ))
    return True


_CLASS_MODS = {
    ANARCHIST_NAME: (LEGENDARY_ANARCHIST, "CrossDLCClassModDefinition", _configure_legendary_anarchist),
    MECHROMANCER_NAME: (LEGENDARY_MECHROMANCER, "ClassModDefinition", _configure_legendary_mechromancer),
}


def _prepare_class_mod(name: str, definition: Any = None) -> None:
    path, kind, configure = _CLASS_MODS[name]
    try:
        if definition is None:
            definition = _find(kind, path)
        if definition is not None and configure(definition):
            _configured_class_mods.add(name)
        else:
            _configured_class_mods.discard(name)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _configured_class_mods.discard(name)
        key = name + ": " + str(exc)
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key)


def _prepare_class_mods() -> None:
    for name in _CLASS_MODS:
        _prepare_class_mod(name)


@hook("WillowGame.WillowItem:InitializeFromDefinitionData", Type.PRE)
def prepare_class_mod_item(_item: Any, args: Any, _ret: Any, _func: Any) -> None:
    if len(_configured_class_mods) == len(_CLASS_MODS):
        return
    data = getattr(args, "NewDefinitionData", None)
    definition = getattr(data, "ItemDefinition", None)
    if definition is None:
        return
    name = str(definition.Name)
    entry = _CLASS_MODS.get(name)
    if entry is not None and name not in _configured_class_mods and _path(definition) == entry[0]:
        _prepare_class_mod(name, definition)


def _configure_myelin() -> bool:
    global _myelin_pending
    definition = _find("SkillDefinition", MYELIN)
    stat = _find("AttributePresentationDefinition", MYELIN + ":AttributePresentationDefinition_45")
    attributes = [_find("AttributeDefinition", path) for path in (*MYELIN_RESISTANCES, MYELIN_SHIELD)]
    if definition is None or stat is None or any(attribute is None for attribute in attributes):
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    by_path = {_path(row.AttributeToModify): row for row in rows}
    if (set(by_path) not in ({MYELIN_RESISTANCES[0], MYELIN_RESISTANCES[1], MYELIN_SHIELD},
                            set((*MYELIN_RESISTANCES, MYELIN_SHIELD))) or len(by_path) != len(rows)):
        raise ValueError("Unexpected Myelin native effects")
    updated = []
    for path, attribute in zip((*MYELIN_RESISTANCES, MYELIN_SHIELD), attributes):
        row = copy.copy(by_path[MYELIN_SHIELD] if path == MYELIN_SHIELD else by_path[MYELIN_RESISTANCES[0]])
        row.AttributeToModify = attribute
        row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(row, field))
            value.BaseValueConstant = .06 if path == MYELIN_SHIELD else -.05
            value.BaseValueScaleConstant = 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
        updated.append(row)
    def signature(values: Any) -> tuple[Any, ...]:
        return tuple((_path(row.AttributeToModify), _layout(row), row.GradeToStartApplyingEffect,
                      row.PerGradeUpgradeInterval, tuple(row.BonusUpgradeList),
                      tuple((round(float(getattr(row, field).BaseValueConstant), 6),
                             float(getattr(row, field).BaseValueScaleConstant),
                             getattr(row, field).BaseValueAttribute, getattr(row, field).InitializationDefinition)
                            for field in ("BaseModifierValue", "PerGradeUpgrade"))) for row in values)
    if signature(rows) != signature(updated):
        definition.SkillEffectDefinitions = updated
        _signatures.clear()
    description = "Increases [skill]Shield Capacity[-skill] and [skill]Elemental Resistance[-skill]."
    if definition.SkillDescription != description:
        definition.SkillDescription = description
    if stat.Description != "Elemental Resistance: $NUMBER$":
        stat.Description = "Elemental Resistance: $NUMBER$"
    register_tuned_skill(MYELIN)
    _myelin_pending = False
    return True


def _wires_rows_signature(rows: Any) -> tuple[Any, ...]:
    return tuple((_path(row.AttributeToModify), int(row.EffectTarget), int(row.ModifierType),
        int(row.GradeToStartApplyingEffect), int(row.PerGradeUpgradeInterval), len(row.BonusUpgradeList),
        tuple((round(float(getattr(row, field).BaseValueConstant),6),
            float(getattr(row, field).BaseValueScaleConstant),
            _path(getattr(row, field).BaseValueAttribute),
            _path(getattr(row, field).InitializationDefinition))
            for field in ('BaseModifierValue','PerGradeUpgrade'))) for row in rows)


def _wires_signature(definition: Any) -> tuple[Any, ...]:
    return (_wires_rows_signature(definition.SkillEffectDefinitions),
        tuple((_path(stat.Attribute), str(stat.Description), bool(stat.bDisplayAsPercentage),
            bool(stat.bDisplayAsInverse), bool(stat.bDontDisplayNumber))
            for stat in definition.SkillEffectPresentations))


def _maintain_wires() -> bool:
    definition = _wires_definition_ref() if _wires_definition_ref is not None else None
    if _wires_pending or definition is None or _wires_signature(definition) != _wires_expected:
        return _configure_wires()
    return True  # No lookups, construction or writes when the cached definition is stable.


def _configure_wires() -> bool:
    global _wires_pending, _wires_definition_ref, _wires_expected
    definition = _find("SkillDefinition", WIRES_DONT_TALK)
    presentation = _find("AttributePresentationDefinition", WIRES_DONT_TALK + ":AttributePresentationDefinition_0")
    electrocute = _find("AttributeDefinition", WIRES_ATTRIBUTES[1])
    if definition is None or presentation is None or electrocute is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    paths = (*WIRES_ATTRIBUTES, *(p for p in SPARKLE_ELEMENTAL_ATTRIBUTES if p not in WIRES_ATTRIBUTES))
    if tuple(_path(row.AttributeToModify) for row in rows) not in (WIRES_ATTRIBUTES, paths):
        raise ValueError("Unexpected Wires Don't Talk native effects")
    before = _wires_rows_signature(rows)
    attributes = { _path(row.AttributeToModify): row.AttributeToModify for row in rows }
    for path in paths:
        if path not in attributes:
            attributes[path] = _find("AttributeDefinition",path)
    if any(attribute is None for attribute in attributes.values()):
        return False
    rows = [copy.copy(rows[i] if i < len(rows) else rows[0]) for i in range(len(paths))]
    for row,path in zip(rows,paths):
        row.AttributeToModify = attributes[path]
        row.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_Self
        row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
        row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
        # Shock channels have their own totals; do not add a second generic elemental row to them.
        amount = .10 if path == WIRES_ATTRIBUTES[1] else .05 if path == WIRES_ATTRIBUTES[0] else .02
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(row, field))
            value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    dot = _find("AttributePresentationDefinition", WIRES_DONT_TALK + ":GR_ElectrocuteDamage")
    if dot is None:
        dot = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElectrocuteDamage",
            template_obj=presentation, flags=int(ObjectFlags.KEEP_ALIVE))
    if dot is None:
        return False
    elemental = _find("AttributePresentationDefinition", WIRES_DONT_TALK + ":GR_ElementalDamage")
    if elemental is None:
        elemental = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElementalDamage",
            template_obj=presentation, flags=int(ObjectFlags.KEEP_ALIVE))
    if elemental is None:
        return False
    if before != _wires_rows_signature(rows):
        definition.SkillEffectDefinitions = rows
        definition_id = int(definition._get_address())
        for address, signature in tuple(_signatures.items()):
            if signature[1] == definition_id:
                _signatures.pop(address,None)  # Refresh Wires only, not every tuned skill.
    for stat, attribute, label in ((elemental,attributes[SPARKLE_ELEMENTAL_ATTRIBUTES[0]],"Elemental Damage"),
                                   (presentation,rows[0].AttributeToModify,"Shock Damage"),
                                   (dot,electrocute,"Electrocute Damage")):
        stat.Attribute, stat.Description = attribute, label + ": $NUMBER$"
        stat.bDisplayAsPercentage, stat.bDisplayAsInverse, stat.bDontDisplayNumber = True, False, False
        stat.bDontDisplayPlusSign, stat.bUseCustomNumberPlacement = False, True
        stat.bEnableTextColor, stat.bValueRemappingEnabled = False, False
        stat.Prefix, stat.Suffix = "", ""
        stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    definition.SkillEffectPresentations = [elemental,presentation,dot]
    definition.SkillDescription = "Increases your [skill]Elemental Damage[-skill], with stronger bonuses to [skill]Shock Damage[-skill] and [skill]Electrocute Damage[-skill]."
    register_tuned_skill(WIRES_DONT_TALK)
    _wires_definition_ref = WeakPointer(definition)
    _wires_expected = _wires_signature(definition)
    _wires_pending = False
    return True


def _configure_cooking() -> bool:
    global _cooking_pending, _cooking_definition_ref
    definition = _find("SkillDefinition", COOKING_UP_TROUBLE)
    stat = _find("AttributePresentationDefinition", COOKING_UP_TROUBLE + ":AttributePresentationDefinition_0")
    if definition is None or stat is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    display = [row for row in rows if row.EffectTarget == unrealsdk.find_enum("EEffectTarget").TARGET_None]
    if len(display) != 1:
        raise ValueError("Unexpected Cooking Up Trouble presentation effect")
    row = display[0]
    changed = len(rows) != 1
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row, field))
        changed |= (abs(float(value.BaseValueConstant) - COOKING_HEAL_PER_RANK) > 1e-6
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = COOKING_HEAL_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    if changed:
        definition.SkillEffectDefinitions = [row]  # Presentation only: no passive regeneration remains.
        _signatures.clear()
    constraints = [copy.copy(item) for item in definition.SkillConstraints]
    retained = [item for item in constraints if _path(item.Evaluator) != COOKING_UP_TROUBLE + ":AttributeExpressionEvaluator_20"]
    if len(retained) != len(constraints):
        definition.SkillConstraints = retained
    definition.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Untracked
    definition.SkillDescription = "[skill]Reloading[-skill] restores a portion of your [skill]Maximum Health[-skill]."
    stat.Description = "Health Restored: $NUMBER$"
    stat.bDisplayPercentAsFloat, stat.FloatPrecision = False, 0
    register_tuned_skill(COOKING_UP_TROUBLE)
    _cooking_definition_ref = WeakPointer(definition)
    _cooking_pending = False
    return True


@hook("WillowGame.WillowWeapon:ReloadDone", Type.PRE)
def begin_cooking_reload(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _cooking_reload_frames.append(None)
    if _cooking_definition_ref is None or weapon is None:
        return
    try:
        address = int(weapon._get_address())
        if (weapon.bDeleteMe or not weapon.bAmmoRefilledDuringReload
                or int(weapon.ReloadCnt) <= int(weapon.AmmoLeftInClipDuringReload)
                or any(frame is not None and frame[0] == address for frame in _cooking_reload_frames[:-1])):
            return
        controller = get_pc(possibly_loading=True)
        context = _context(controller, local_verified=True)
        if context is None:
            return
        world, pawn, identity = context
        if pawn.IsInjuredDead() or pawn.Weapon != weapon or weapon.Instigator != pawn or weapon.WorldInfo != world:
            return
        _cooking_reload_frames[-1] = (address, WeakPointer(controller), identity)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _cooking_error(exc)


@hook("WillowGame.WillowWeapon:ReloadDone", Type.POST_UNCONDITIONAL)
def finish_cooking_reload(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    if not _cooking_reload_frames:
        return
    frame = _cooking_reload_frames.pop()
    if frame is None or _cooking_definition_ref is None:
        return
    try:
        controller, definition = frame[1](), _cooking_definition_ref()
        context = _context(controller)
        if context is None or definition is None or context[2] != frame[2]:
            return
        world, pawn, _ = context
        if (weapon is None or weapon.bDeleteMe or int(weapon._get_address()) != frame[0]
                or pawn.Weapon != weapon or weapon.Instigator != pawn or weapon.WorldInfo != world or pawn.IsInjuredDead()):
            return
        rank = max(0, int(controller.GetSkillGrade(definition)))
        if rank <= 0:
            return
        health, maximum = float(pawn.GetHealth()), float(pawn.GetMaxHealth())
        if math.isfinite(health) and math.isfinite(maximum) and 0. < health < maximum:
            pawn.SetHealth(min(maximum, health + maximum * COOKING_HEAL_PER_RANK * rank))
            # Do not access the pawn again after native healing callbacks.
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _cooking_error(exc)


def _cooking_error(exc: Exception) -> None:
    key = "Cooking Up Trouble: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_fancy() -> bool:
    global _fancy_pending
    definition = _find("SkillDefinition", FANCY_MATHEMATICS)
    shield = _find("AttributeDefinition", FANCY_SHIELD_PERCENT)
    initializers = [_find("AttributeInitializationDefinition", path) for path in FANCY_FORMULAS]
    if definition is None or shield is None or any(item is None for item in initializers):
        return False
    changes = []
    for initializer in initializers:
        if initializer is None:
            return False
        formula = copy.copy(initializer.ValueFormula)
        level = copy.copy(formula.Level)
        if _path(level.BaseValueAttribute) not in (
                "D_Attributes.HealthResourcePool.HealthCurrentPercentOfMaxValue", FANCY_SHIELD_PERCENT):
            raise ValueError("Unexpected Fancy Mathematics scaling source")
        if level.BaseValueAttribute != shield:
            level.BaseValueAttribute = shield
            formula.Level = level
            changes.append((initializer, formula))
    for initializer, formula in changes:
        initializer.ValueFormula = formula
    if changes:
        _signatures.clear()
    description = ("Improves [skill]Shield Recharge Delay[-skill] and [skill]Shield Recharge Rate[-skill] "
                   "based on how low your [skill]shield[-skill] is. The lower your [skill]shield[-skill], "
                   "the greater the bonuses.")
    if definition.SkillDescription != description:
        definition.SkillDescription = description
    register_tuned_skill(FANCY_MATHEMATICS)
    _fancy_pending = False
    return True


def _configure_better_half() -> bool:
    global _better_pending
    definition = _find("SkillDefinition", THE_BETTER_HALF)
    clip = _find("AttributeDefinition", BETTER_CLIP_PERCENT)
    stat = _find("AttributePresentationDefinition", THE_BETTER_HALF + ":AttributePresentationDefinition_0")
    if definition is None or clip is None or stat is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    old_display_path = THE_BETTER_HALF + ":GR_MaximumFireRate"
    display_path = THE_BETTER_HALF + ":GR_MaximumFireRateDisplay"
    if (not rows or _path(rows[0].AttributeToModify) != "D_Attributes.Weapon.WeaponFireInterval"
            or any(_path(row.AttributeToModify) not in ("D_Attributes.Weapon.WeaponFireInterval", old_display_path, display_path) for row in rows)):
        raise ValueError("Unexpected The Better Half effects")
    display = _find("DesignerAttributeDefinition", display_path)
    resolver = _find("DesignerAttributeContextResolver", display_path + ".GR_DisplayResolver")
    if display is None or resolver is None:
        template = _find("DesignerAttributeDefinition", ANARCHY_STACK_CAP)
        if template is None or not template.ContextResolverChain:
            return False
        if display is None:
            display = unrealsdk.construct_object("DesignerAttributeDefinition", definition, "GR_MaximumFireRateDisplay",
                template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
            if display is None:
                return False
        if resolver is None:
            resolver = unrealsdk.construct_object("DesignerAttributeContextResolver", display, "GR_DisplayResolver",
                template_obj=template.ContextResolverChain[0], flags=int(ObjectFlags.KEEP_ALIVE))
            if resolver is None:
                return False
        # A private designer value must never resolve to the weapon's FireInterval.
        zero = copy.copy(rows[0].BaseModifierValue)
        zero.BaseValueConstant, zero.BaseValueScaleConstant = 0., 1.
        zero.BaseValueAttribute = zero.InitializationDefinition = None
        display.ValueName = resolver.ValueName = "GR_BetterHalfMaximumFireRate"
        display.BaseValue = copy.copy(zero)
        resolver.BaseValue = copy.copy(zero)
        display.bSearchAttributeByName = False
        display.ContextResolverChain = [resolver]
    # Native resolver chain: .20 * clamp(magazine_fraction, .5, 1) - .20.
    # No initializer scaling or nested initialization in conditional branches.
    def value(amount: float, attribute: Any = None) -> Any:
        result = copy.copy(rows[0].BaseModifierValue)
        result.BaseValueConstant, result.BaseValueScaleConstant = amount, 1.
        result.BaseValueAttribute, result.InitializationDefinition = attribute, None
        return result
    coefficient = _find("AttributeDefinition", THE_BETTER_HALF + ":GR_FireRatePerRank")
    if coefficient is None:
        coefficient = unrealsdk.construct_object("AttributeDefinition", definition, "GR_FireRatePerRank",
            template_obj=clip, flags=int(ObjectFlags.KEEP_ALIVE))
    if coefficient is None:
        return False
    conditional_path = THE_BETTER_HALF + ":GR_FireRatePerRank.GR_BoundedValue"
    bounded = _find("ConditionalAttributeValueResolver", conditional_path)
    if bounded is None:
        bounded = unrealsdk.construct_object("ConditionalAttributeValueResolver", coefficient, "GR_BoundedValue",
            flags=int(ObjectFlags.KEEP_ALIVE))
    if bounded is None:
        return False
    comparisons = unrealsdk.find_enum("EComparisonOperator")
    usage = unrealsdk.find_enum("EOperandUsage").OPERAND_PreferAttribute
    cases = []
    for operator, threshold, amount in ((comparisons.OPERATOR_GreaterThanOrEqual, 1., 1.),
                                         (comparisons.OPERATOR_LessThanOrEqual, .5, .5)):
        expression = unrealsdk.make_struct("Engine.AttributeExpression.AttributeExpressionData",
            AttributeOperand1=clip, ComparisonOperator=operator, Operand2Usage=usage,
            AttributeOperand2=None, ConstantOperand2=threshold)
        cases.append(unrealsdk.make_struct("Engine.AttributeInitializationDefinition.ConditionalValueExpression",
            BaseValueIfTrue=value(amount), Expressions=[expression]))
    choices = copy.copy(bounded.ValueExpressions)
    choices.bEnabled, choices.ConditionalExpressionList = True, cases
    # ConditionalAttributeValueResolver reads raw attribute data. Keep nested
    # initializers out of its default branch: return the magazine fraction.
    choices.DefaultBaseValue = value(0., clip)
    bounded.ValueExpressions = choices
    arithmetic = []
    operands = unrealsdk.find_enum("EMathValueResolverOperand")
    previous = unrealsdk.find_enum("EMathValueResolverArg1Option").MATHRESOLVEARG1_UsePreviousValue
    for name, operand in (("GR_ScaleFraction", operands.MATHRESOLVEROPERAND_Mul),
                          ("GR_SubtractMaximum", operands.MATHRESOLVEROPERAND_Sub)):
        resolver_path = THE_BETTER_HALF + ":GR_FireRatePerRank." + name
        operation = _find("SimpleMathValueResolver", resolver_path)
        if operation is None:
            operation = unrealsdk.construct_object("SimpleMathValueResolver", coefficient, name,
                flags=int(ObjectFlags.KEEP_ALIVE))
        if operation is None:
            return False
        operation.Arg1Option, operation.Operand = previous, operand
        operation.Arg1Attribute, operation.Argument = value(0.), value(.20)
        arithmetic.append(operation)
    desired_resolvers = [bounded, *arithmetic]
    if list(coefficient.ValueResolverChain) != desired_resolvers:
        coefficient.ValueResolverChain = desired_resolvers
        _signatures.clear()
    updated = []
    for target in (rows[0].EffectTarget, unrealsdk.find_enum("EEffectTarget").TARGET_None):
        row = copy.copy(rows[0]);row.EffectTarget = target
        preview = target == unrealsdk.find_enum("EEffectTarget").TARGET_None
        if preview:
            row.AttributeToModify = display
            row.ModifierType = unrealsdk.find_enum("EModifierType").MT_PostAdd
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            data = copy.copy(getattr(row, field))
            data.BaseValueConstant, data.BaseValueScaleConstant = (.10 if preview else 0.), 1.
            data.BaseValueAttribute = None if preview else coefficient
            data.InitializationDefinition = None
            setattr(row, field, data)
        updated.append(row)
    def signature(values: Any) -> tuple[Any, ...]:
        return tuple((row.AttributeToModify, row.EffectTarget, row.ModifierType, tuple((round(float(getattr(row, field).BaseValueConstant), 6),
            float(getattr(row, field).BaseValueScaleConstant), getattr(row, field).BaseValueAttribute,
            getattr(row, field).InitializationDefinition) for field in ("BaseModifierValue", "PerGradeUpgrade"))) for row in values)
    if signature(rows) != signature(updated):
        definition.SkillEffectDefinitions = updated
        _signatures.clear()
    constraints = [copy.copy(item) for item in definition.SkillConstraints]
    retained = [item for item in constraints if _path(item.Evaluator) != THE_BETTER_HALF + ":AttributeExpressionEvaluator_20"]
    if len(retained) != len(constraints):
        definition.SkillConstraints = retained
    definition.SkillDescription = ("Increases [skill]Fire Rate[-skill] as your [skill]Magazine[-skill] empties, "
        "reaching the maximum bonus at half a magazine or less.")
    stat.Attribute = display
    stat.Description = "Maximum Fire Rate: $NUMBER$"
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    register_tuned_skill(THE_BETTER_HALF)
    _better_pending = False
    key = "The Better Half signed curve configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] The Better Half configured: signed fire-interval coefficient 0 to -10% per rank, capped at half magazine")
    return True


def _configure_sterner() -> bool:
    global _sterner_pending, _sterner_main_ref, _sterner_helper_ref
    definition = _find("SkillDefinition", MADE_OF_STERNER_STUFF)
    stat = _find("AttributePresentationDefinition", MADE_OF_STERNER_STUFF + ":AttributePresentationDefinition_0")
    attributes = [_find("AttributeDefinition", path) for path in STERNER_RESISTANCES]
    if definition is None or stat is None or any(attribute is None for attribute in attributes):
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    candidates = [row for row in rows if _path(row.AttributeToModify) == STERNER_RESISTANCES[0]]
    if not candidates:
        raise ValueError("Made of Sterner Stuff native resistance template unavailable")
    helper = _find("SkillDefinition", MADE_OF_STERNER_STUFF + ":GR_Resistance")
    if helper is None:
        helper = unrealsdk.construct_object("SkillDefinition", definition, "GR_Resistance",
            template_obj=definition, flags=int(ObjectFlags.KEEP_ALIVE))
        if helper is None:
            return False
        effects = []
        for attribute in attributes:
            row = copy.copy(candidates[0])
            row.AttributeToModify, row.EffectTarget = attribute, unrealsdk.find_enum("EEffectTarget").TARGET_Self
            row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
            for field in ("BaseModifierValue", "PerGradeUpgrade"):
                value = copy.copy(getattr(row, field))
                value.BaseValueConstant, value.BaseValueScaleConstant = -STERNER_RESISTANCE_PER_RANK_PER_STACK, 1.
                value.BaseValueAttribute = value.InitializationDefinition = None
                setattr(row, field, value)
            effects.append(row)
        helper.SkillEffectDefinitions = effects
        helper.bSubjectToGradeRules, helper.MaxGrade = False, 1
        helper.DurationType = unrealsdk.find_enum("EEffectDurationType").DURATION_Timed
        helper.InitialDuration = STERNER_DURATION
        helper.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Untracked
        helper.BehaviorProviderDefinition = helper.TrackedActiveSkill = helper.CustomStackCount = None
        helper.SkillEffectPresentations, helper.DamageEvents, helper.KillEvents = [], [], []
    display = copy.copy(candidates[0])
    display.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(display, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = -STERNER_RESISTANCE_PER_RANK_PER_STACK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(display, field, value)
    if (len(rows) != 1 or rows[0].EffectTarget != display.EffectTarget
            or any(abs(float(getattr(rows[0], field).BaseValueConstant) + STERNER_RESISTANCE_PER_RANK_PER_STACK) > 1e-6
                   or getattr(rows[0], field).BaseValueAttribute is not None
                   for field in ("BaseModifierValue", "PerGradeUpgrade"))):
        definition.SkillEffectDefinitions = [display]  # Remove all passive, pet and melee effects.
        _signatures.clear()
    definition.SkillEffectPresentations = [stat]
    definition.SkillDescription = ("Taking damage grants stacking [skill]Damage Resistance[-skill]. "
        "Taking damage again refreshes the duration.")
    stat.Description = "Damage Resistance per Stack: $NUMBER$<br>Maximum Stacks: 5<br>Duration: 10 seconds"
    stat.bDisplayAsPercentage = True
    stat.bDisplayPercentAsFloat, stat.FloatPrecision = True, 1
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_OppositeSign
    register_tuned_skill(MADE_OF_STERNER_STUFF)
    _sterner_main_ref, _sterner_helper_ref = WeakPointer(definition), WeakPointer(helper)
    _sterner_pending = False
    return True


def _sync_sterner(controller: Any, manager: Any, skills: Any, identity: Any) -> bool:
    """Use the existing maintenance snapshot; callbacks require its caller to return."""
    global _sterner_state
    helper = _sterner_helper_ref() if _sterner_helper_ref is not None else None
    if helper is None:
        return False
    existing = next((skill for skill in skills if skill.Definition == helper and skill.SkillInstigator == controller), None)
    state = _sterner_state
    rank = _effective_ranks.get(MADE_OF_STERNER_STUFF, 0)
    if existing is None:
        if (state is not None and state.get('pending') and state['identity'] == identity
                and float(controller.WorldInfo.TimeSeconds) < state['pending_until'] and rank > 0):
            return False
        _sterner_state = None
        return False
    if (state is None or state['identity'] != identity or rank <= 0 or controller.Pawn.IsInjuredDead()
            or float(controller.WorldInfo.TimeSeconds) >= state['expires']):
        _sterner_state = None
        manager.DeactivateSkill(controller, helper)
        return True
    state['skill'] = WeakPointer(existing)
    if state.pop('pending', False):
        existing.StartTime = state['expires'] - STERNER_DURATION
    if int(existing.Grade) != rank * state['stacks']:
        existing.UpdateGrade(rank * state['stacks'])
        return True
    return False


@hook("WillowGame.WillowPlayerPawn:TakeDamage", Type.PRE)
def begin_sterner_damage(pawn: Any, args: Any, _ret: Any, _func: Any) -> None:
    _sterner_damage_frames.append(None)
    if _sterner_main_ref is None or _sterner_source_ref is None or pawn is None:
        return
    try:
        if not math.isfinite(float(args.Damage)) or float(args.Damage) <= 0.:
            return
        controller = get_pc(possibly_loading=True)
        if controller is None or controller.Pawn != pawn:
            return
        context = _context(controller, local_verified=True)
        if context is None or pawn.IsInjuredDead() or any(frame is not None for frame in _sterner_damage_frames[:-1]):
            return
        health, shield = float(pawn.GetHealth()), float(pawn.GetShieldStrength())
        if math.isfinite(health) and math.isfinite(shield):
            _sterner_damage_frames[-1] = (WeakPointer(controller), context[2], health, shield)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _sterner_error(exc)


@hook("WillowGame.WillowPlayerPawn:TakeDamage", Type.POST_UNCONDITIONAL)
def finish_sterner_damage(_pawn: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _sterner_state
    if not _sterner_damage_frames:
        return
    frame = _sterner_damage_frames.pop()
    if frame is None or _sterner_main_ref is None or _sterner_helper_ref is None:
        return
    try:
        controller = frame[0]()
        context = _context(controller)
        main, helper = _sterner_main_ref(), _sterner_helper_ref()
        if context is None or context[2] != frame[1] or main is None or helper is None:
            return
        world, pawn, identity = context
        if pawn != _pawn or pawn.IsInjuredDead():
            return
        health, shield = float(pawn.GetHealth()), float(pawn.GetShieldStrength())
        if not math.isfinite(health) or not math.isfinite(shield) or max(0.,frame[2]-health)+max(0.,frame[3]-shield) <= 0.:
            return
        source = _sterner_source_ref() if _sterner_source_ref is not None else None
        active = unrealsdk.find_enum("ESkillState").SKILL_Active
        if (source is None or source.Definition != main or source.SkillInstigator != controller
                or source.SkillState != active):
            return
        rank, now = max(0,int(source.Grade)), float(world.TimeSeconds)
        if rank <= 0 or not math.isfinite(now):
            return
        state = _sterner_state
        if (state is not None and state['identity'] == identity and state.get('pending')
                and now < state['pending_until']):
            state['stacks'], state['expires'] = min(5,state['stacks']+1), now + STERNER_DURATION
            return
        live = state['skill']() if state is not None and state['identity'] == identity else None
        if state is not None and live is not None and live.SkillInstigator == controller and live.Definition == helper and live.SkillState == active:
            stacks = min(5, state['stacks'] + 1) if now < state['expires'] else 1
            state['stacks'], state['expires'] = stacks, now + STERNER_DURATION
            if float(live.StartTime) != now:
                live.StartTime = now
            if int(live.Grade) != rank * stacks:
                live.UpdateGrade(rank * stacks)
            return  # UpdateGrade may invalidate every Skill in the previous context.
        manager = controller.GetSkillManager()
        if manager is None or getattr(manager, 'bUpdatingSkills', False):
            return
        # Reconcile an orphan only when creating a new buff, never scan every hit.
        if any(skill.Definition == helper and skill.SkillInstigator == controller for skill in manager.ActiveSkills):
            _sterner_state = None
            manager.DeactivateSkill(controller, helper)
            return
        reservation: dict[str, Any] = dict(identity=identity, stacks=1, expires=now + STERNER_DURATION, skill=lambda:None,
                                          pending=True, pending_until=now+2.)
        _sterner_state = reservation
        if manager.ActivateSkill(controller, helper, None, rank) is False:
            if _sterner_state is reservation:
                _sterner_state = None
            raise RuntimeError("Made of Sterner Stuff activation rejected")
        controller = frame[0]()
        context = _context(controller)
        if (context is None or context[2] != identity or _sterner_state is not reservation
                or _sterner_helper_ref is None or _sterner_helper_ref() != helper):
            return
        manager = controller.GetSkillManager()  # Fresh manager/snapshot after activation callbacks.
        if manager is None:
            return
        live = next((skill for skill in manager.ActiveSkills if skill.Definition == helper and skill.SkillInstigator == controller), None)
        if live is not None:
            reservation['skill'], reservation['pending'] = WeakPointer(live), False
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _sterner_error(exc)


def _sterner_error(exc: Exception) -> None:
    key = "Made of Sterner Stuff: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _cleanup_sterner(controller: Any) -> None:
    global _sterner_state
    helper = _sterner_helper_ref() if _sterner_helper_ref is not None else None
    _sterner_state = None
    if helper is not None and controller is not None and not controller.bDeleteMe:
        controller_ref = WeakPointer(controller)
        _hide_burn_hud(controller, sterner=True)
        controller = controller_ref()
        if controller is None or controller.bDeleteMe:
            return
        manager = controller.GetSkillManager()
        if manager is not None:
            manager.DeactivateSkill(controller, helper)


def _configure_upshot() -> bool:
    global _upshot_pending
    branch = _find("SkillTreeBranchDefinition", BEST_FRIENDS_BRANCH)
    definition = _find("SkillDefinition", UPSHOT_ROBOT)
    sharing = _find("SkillDefinition", SHARING_IS_CARING)
    stack = _find("SkillDefinition", UPSHOT_ROBOT + "_DamageStack")
    damage = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponDamage")
    template = _find("AttributePresentationDefinition", UPSHOT_ROBOT + ":AttributePresentationDefinition_5")
    if (branch is None or definition is None or sharing is None or stack is None
            or damage is None or template is None):
        return False
    counter = _find("DesignerAttributeDefinition", "GD_Tulip_Mechromancer_Skills.Misc.Att_UpshotRobot_MeleeDamageStacks")
    if counter is None:
        return False
    if not stack.SkillConstraints:
        raise ValueError("Upshot Robot native stack constraint unavailable")
    limit_path = UPSHOT_ROBOT + "_DamageStack:GR_StackLimit"
    limit = _find("AttributeExpressionEvaluator", limit_path)
    if limit is None:
        limit = unrealsdk.construct_object("AttributeExpressionEvaluator", stack, "GR_StackLimit",
            flags=int(ObjectFlags.KEEP_ALIVE))
    if limit is None:
        return False
    limit.Expression = unrealsdk.make_struct("Engine.AttributeExpression.AttributeExpressionData",
        AttributeOperand1=counter,
        ComparisonOperator=unrealsdk.find_enum("EComparisonOperator").OPERATOR_LessThan,
        Operand2Usage=unrealsdk.find_enum("EOperandUsage").OPERAND_PreferAttribute,
        AttributeOperand2=None, ConstantOperand2=15.)
    constraints = [copy.copy(item) for item in stack.SkillConstraints
                   if _path(getattr(item, "Evaluator", None)) != limit_path]
    cap = copy.copy(stack.SkillConstraints[0])
    cap.Evaluator, cap.EvaluatorDefinitions = limit, []
    cap.bApplyConstraintOnActivatation = True
    cap.bApplyConstraintWhileActive = cap.bApplyConstraintWhilePaused = False
    cap.OnFailure = unrealsdk.find_enum("ESkillState").SKILL_Deactivated
    tiers = [copy.copy(tier) for tier in branch.Tiers]
    if len(tiers) != 6 or len(tiers[2].Skills) < 2 or len(tiers[5].Skills) != 1:
        raise ValueError("Unexpected Best Friends Forever tree layout")
    current = (_path(tiers[2].Skills[1]), _path(tiers[5].Skills[0]))
    expected = (SHARING_IS_CARING, UPSHOT_ROBOT)
    if current not in ((UPSHOT_ROBOT, SHARING_IS_CARING), expected):
        raise ValueError("Upshot Robot / Sharing is Caring swap cells were changed externally")
    rows = [copy.copy(row) for row in stack.SkillEffectDefinitions]
    own = [row for row in rows if row.EffectTarget == unrealsdk.find_enum("EEffectTarget").TARGET_Self
           and _path(row.AttributeToModify) == "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier"]
    if len(own) != 1:
        raise ValueError("Upshot Robot player stack template unavailable")
    melee_changed = False
    for row in rows:
        if _path(row.AttributeToModify) != "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier":
            continue
        for field, amount in (("BaseModifierValue", .10), ("PerGradeUpgrade", 0.)):
            value = copy.copy(getattr(row, field))
            melee_changed |= not (math.isclose(float(value.BaseValueConstant), amount, abs_tol=1e-6)
                and float(value.BaseValueScaleConstant) == 1.
                and value.BaseValueAttribute is None and value.InitializationDefinition is None)
            value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    gun = copy.copy(own[0]);gun.AttributeToModify = damage
    for field, amount in (("BaseModifierValue", .10), ("PerGradeUpgrade", 0.)):
        value = copy.copy(getattr(gun, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(gun, field, value)
    existing = [index for index,row in enumerate(rows) if row.AttributeToModify == damage
                and row.EffectTarget == gun.EffectTarget]
    if len(existing) > 1:
        raise ValueError("Duplicate Upshot Robot gun damage effects")
    changed = melee_changed or not existing
    if existing:
        old = rows[existing[0]]
        changed |= any(abs(float(getattr(old,field).BaseValueConstant)-amount) > 1e-6
                      or getattr(old,field).BaseValueAttribute is not None
                      or getattr(old,field).InitializationDefinition is not None
                      for field,amount in (("BaseModifierValue",.10),("PerGradeUpgrade",0.)))
        rows[existing[0]] = gun
    else:
        rows.append(gun)
    presentation = _find("AttributePresentationDefinition", UPSHOT_ROBOT + ":GR_GunDamagePerStack")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_GunDamagePerStack",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
        if presentation is None:
            return False
        presentation.Attribute, presentation.Description = damage, "Gun Damage: $NUMBER$ per stack"
        presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    presentation.Attribute, presentation.Description = damage, "Gun Damage: $NUMBER$ per stack"
    presentation.bDisplayAsPercentage, presentation.bDontDisplayNumber = True, False
    presentation.bDontDisplayPlusSign, presentation.bDisplayAsInverse = False, False
    presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    for stat in definition.SkillEffectPresentations:
        if _path(getattr(stat,"Attribute",None)) == "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier":
            stat.Description = "Melee Damage: $NUMBER$ per stack"
            stat.bDisplayAsPercentage, stat.bDontDisplayNumber = True, False
            stat.bDontDisplayPlusSign, stat.bDisplayAsInverse = False, False
            stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    if current != expected:
        middle, capstone = list(tiers[2].Skills), list(tiers[5].Skills)
        middle[1], capstone[0] = sharing, definition
        tiers[2].Skills, tiers[5].Skills = middle, capstone
        branch.Tiers = tiers
        if (_path(branch.Tiers[2].Skills[1]), _path(branch.Tiers[5].Skills[0])) != expected:
            raise RuntimeError("Gaige skill swap did not retain the requested positions")
    if changed:
        stack.SkillEffectDefinitions = rows
        _signatures.clear()
    display_rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    display_changed = False
    for row in display_rows:
        if row.AttributeToModify != damage and _path(row.AttributeToModify) != "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier":
            continue
        for field, amount in (("BaseModifierValue", .10), ("PerGradeUpgrade", 0.)):
            value = copy.copy(getattr(row, field))
            display_changed |= not (math.isclose(float(value.BaseValueConstant), amount, abs_tol=1e-6)
                and float(value.BaseValueScaleConstant) == 1.
                and value.BaseValueAttribute is None and value.InitializationDefinition is None)
            value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    if not any(row.AttributeToModify == damage for row in display_rows):
        display = copy.copy(gun);display.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
        display_rows.append(display)
        display_changed = True
    if display_changed:
        definition.SkillEffectDefinitions = display_rows
    presentations = list(definition.SkillEffectPresentations)
    if presentation not in presentations:
        definition.SkillEffectPresentations = [*presentations, presentation]
    description = ("While [skill]Deathtrap[-skill] is active, kills made by [skill]Deathtrap[-skill] or yourself "
        "increase [skill]Deathtrap's Duration[-skill] and grant both of you a stacking [skill]Melee Damage[-skill] bonus. "
        "Each stack also increases your [skill]Gun Damage[-skill], up to 15 stacks. "
        "Bonuses are lost when [skill]Deathtrap[-skill] goes away.")
    if definition.SkillDescription != description:
        definition.SkillDescription = description
    stack.SkillConstraints = [*constraints, cap]
    register_tuned_skill(UPSHOT_ROBOT)
    register_tuned_skill(UPSHOT_ROBOT + "_DamageStack")
    _upshot_pending = False
    return True


def _configure_more_pep() -> bool:
    global _pep_pending, _pep_shock_type, _pep_enemy_opinion, _pep_definition_address
    definition = _find("SkillDefinition", MORE_PEP)
    display_attribute = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponPerShotAccuracyImpulse")
    template = _find("AttributePresentationDefinition", MORE_PEP + ":AttributePresentationDefinition_0")
    if definition is None or display_attribute is None or template is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if not rows:
        raise ValueError("More Pep native presentation template unavailable")
    chances = dict(zip(STATUS_CHANCE_ATTRIBUTES, (.08, .04, .04, .04), strict=True))
    changed = False
    for row in rows:
        amount = chances.get(_path(row.AttributeToModify) or "")
        if amount is None:
            continue
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(row, field))
            changed |= (value.BaseValueConstant != amount or value.BaseValueScaleConstant != 1.
                        or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
            value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    presentation = _find("AttributePresentationDefinition", MORE_PEP + ":GR_ElectrocuteDuration")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElectrocuteDuration",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
        if presentation is None:
            return False
        presentation.Attribute, presentation.Description = display_attribute, "Electrocute Duration: $NUMBER$"
        presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    none_target = unrealsdk.find_enum("EEffectTarget").TARGET_None
    if not any(row.AttributeToModify == display_attribute and row.EffectTarget == none_target for row in rows):
        display = copy.copy(rows[0]);display.AttributeToModify, display.EffectTarget = display_attribute, none_target
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(display, field))
            value.BaseValueConstant, value.BaseValueScaleConstant = .40, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(display, field, value)
        rows.append(display)
        changed = True
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    presentations = list(definition.SkillEffectPresentations)
    if presentation not in presentations:
        definition.SkillEffectPresentations = [*presentations, presentation]
    suffix = " Also increases the duration of [skill]Electrocute[-skill] effects you apply."
    if suffix not in definition.SkillDescription:
        definition.SkillDescription += suffix
    register_tuned_skill(MORE_PEP)
    _pep_definition_address = int(definition._get_address())
    _pep_shock_type = int(unrealsdk.find_enum("EStatusEffectType").STATUS_EFFECT_Shock)
    _pep_enemy_opinion = int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)
    _pep_pending = False
    return True


def _same_duration(left: Any, right: Any) -> bool:
    return (left.BaseValueAttribute == right.BaseValueAttribute
            and left.InitializationDefinition == right.InitializationDefinition
            and math.isclose(float(left.BaseValueConstant), float(right.BaseValueConstant), rel_tol=1e-6, abs_tol=1e-7)
            and math.isclose(float(left.BaseValueScaleConstant), float(right.BaseValueScaleConstant), rel_tol=1e-6, abs_tol=1e-7))


def _set_pep_scope(scope: Any, active: bool) -> None:
    definition = scope['definition']()
    if definition is None or scope['active'] == active:
        return
    expected = scope['base'] if active else scope['scaled']
    if not _same_duration(definition.BaseDuration, expected):
        scope['active'] = False
        return  # Preserve changes made by another modifier during the application.
    scope['active'] = active
    desired = scope['scaled'] if active else scope['base']
    try:
        definition.BaseDuration = copy.copy(desired)
        if not _same_duration(definition.BaseDuration, desired):
            raise RuntimeError("More Pep duration formula did not persist")
    except (AttributeError, TypeError, ValueError, RuntimeError):
        definition.BaseDuration = copy.copy(scope['base'])
        scope['active'] = False
        raise


def _cleanup_pep_scopes() -> None:
    for index in range(len(_pep_frames)-1, -1, -1):
        frame = _pep_frames[index]
        if frame is not None and frame['scope'] is not None:
            try:
                _set_pep_scope(frame['scope'], False)
            except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
                _pep_error(exc)
        _pep_frames[index] = None


@hook("WillowGame.StatusEffectsComponent:ApplyStatusEffect", Type.PRE)
def begin_pep_status(component: Any, args: Any, _ret: Any, _func: Any) -> None:
    """Scope More Pep duration and confirm Outburst status-charge gains."""
    _begin_burn_status(component,args)
    _begin_outburst_status(component,args)
    if _pep_source_ref is None:
        _pep_frames.append(None)
        return
    frame: dict[str, Any] = dict(scope=None,parent=None)
    _pep_frames.append(frame)
    try:
        definition = args.StatusEffectDefinition
        if definition is None:
            return
        address = int(definition._get_address())
        for previous in reversed(_pep_frames[:-1]):
            scope = previous['scope'] if previous is not None else None
            if scope is not None and scope['active'] and scope['address'] == address:
                frame['parent'] = scope
                _set_pep_scope(scope,False)
                break
        kind = int(definition.StatusEffectType)
        pep_ref = _pep_source_ref
        pep = pep_ref is not None and kind == _pep_shock_type and not definition.bIsInfiniteDuration
        if not pep:
            return
        controller = get_pc(possibly_loading=True)
        if controller is None:
            return
        context = _context(controller,local_verified=True)
        if context is None:
            return
        world, pawn, identity = context
        author = args.InstigatedBy
        if author is None and args.bIsFromSpreading:
            author = getattr(args.SpreadSource,'EventInstigator',None)
        if author is None and args.DamageCauser is not None:
            resolve = getattr(args.DamageCauser,'GetControllerResponsibleForDamage',None)
            if callable(resolve):
                author = resolve()
        target = component.OwnerTarget
        if (author not in (controller,pawn) or target is None or target == pawn or target.bDeleteMe
                or target.WorldInfo != world or not callable(getattr(target,'GetOpinion',None))
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        if not pep or pep_ref is None:
            return
        source = pep_ref()
        if (source is None or source.SkillInstigator != controller or source.Definition is None
                or int(source.Definition._get_address()) != _pep_definition_address
                or source.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Active or int(source.Grade)<=0):
            return
        base = copy.copy(definition.BaseDuration)
        scale = float(base.BaseValueScaleConstant)
        if not math.isfinite(scale):
            return
        scaled = copy.copy(base)
        scaled.BaseValueScaleConstant = scale*(1.+.40*int(source.Grade))
        if not math.isfinite(float(scaled.BaseValueScaleConstant)):
            return
        scope = dict(definition=WeakPointer(definition),address=address,base=base,scaled=scaled,active=False)
        frame['scope'] = scope
        _set_pep_scope(scope,True)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _pep_error(exc)


@hook("WillowGame.StatusEffectsComponent:ApplyStatusEffect", Type.POST_UNCONDITIONAL)
def finish_pep_status(_component: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _finish_outburst_status()
    _finish_burn_status()
    if not _pep_frames:
        return
    frame = _pep_frames.pop()
    if frame is None:
        _observe_sparkle_status(_component, _args)
        return
    try:
        if frame['scope'] is not None:
            _set_pep_scope(frame['scope'], False)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _pep_error(exc)
    finally:
        try:
            if frame['parent'] is not None:
                _set_pep_scope(frame['parent'], True)
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            _pep_error(exc)
    _observe_sparkle_status(_component, _args)


def _pep_error(exc: Exception) -> None:
    key = "More Pep duration: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _received_damage_attributes(owner: Any) -> dict[str, Any] | None:
    owner_path = _path(owner)
    if owner_path is None:
        return None
    attributes = {field: _find("AttributeDefinition", "D_Attributes.DamageSourceModifiers." + field)
                  for field in GORILLA_FIELDS}
    template = attributes.get("ReceivedBulletDamageModifier")
    if template is None:
        return None
    for field, attribute in attributes.items():
        if attribute is not None:
            continue
        attribute = _gorilla_attributes.get(field)
        if attribute is None:
            path = owner_path + ":GR_" + field
            attribute = _find("AttributeDefinition", path)
            if attribute is None:
                attribute = unrealsdk.construct_object("AttributeDefinition", owner, "GR_" + field,
                    template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
            if attribute is None or not template.ValueResolverChain:
                return None
            resolver = _find("ObjectPropertyAttributeValueResolver", path + ".GR_ReceivedValue")
            if resolver is None:
                resolver = unrealsdk.construct_object("ObjectPropertyAttributeValueResolver", attribute, "GR_ReceivedValue",
                    template_obj=template.ValueResolverChain[0], flags=int(ObjectFlags.KEEP_ALIVE))
            if resolver is None:
                return None
            resolver.PropertyName, resolver.CachedProperty = field, None
            attribute.ValueResolverChain = [resolver]
            if str(attribute.ValueResolverChain[0].PropertyName) != field:
                raise RuntimeError("Private received-damage resolver was not retained")
            _gorilla_attributes[field] = attribute
        attributes[field] = attribute
    return attributes


def _configure_gorillas() -> bool:
    global _gorilla_pending, _gorilla_definition_id
    definition = _find("SkillDefinition", FIVE_GORILLAS)
    stat = _find("AttributePresentationDefinition", FIVE_GORILLAS + ":AttributePresentationDefinition_0")
    if definition is None or stat is None:
        return False
    attributes = _received_damage_attributes(definition)
    if attributes is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if not rows or any(_path(row.AttributeToModify) != "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier" for row in rows):
        raise ValueError("Unexpected Strength of Five Gorillas effects")
    display = copy.copy(rows[0]);display.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(display, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = GORILLA_DAMAGE_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(display, field, value)
    if (len(rows) != 1 or rows[0].EffectTarget != display.EffectTarget
            or any(abs(float(getattr(rows[0],field).BaseValueConstant)-GORILLA_DAMAGE_PER_RANK) > 1e-6
                   or getattr(rows[0],field).BaseValueAttribute is not None
                   for field in ("BaseModifierValue","PerGradeUpgrade"))):
        definition.SkillEffectDefinitions = [display]
        _signatures.clear()
    definition.SkillDescription = "Increases all [skill]damage[-skill] dealt by you and [skill]Deathtrap[-skill]."
    stat.Description = "Damage: $NUMBER$"
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    register_tuned_skill(FIVE_GORILLAS)
    _gorilla_definition_id = int(definition._get_address())
    _gorilla_attributes.update(attributes)
    _gorilla_pending = False
    key = "Strength of Five Gorillas configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Strength of Five Gorillas configured: +4% damage per rank, Gaige and Deathtrap")
    return True


def _damage_source_fields(source: Any) -> tuple[str, ...]:
    name = str(source.Name) if source is not None else ""
    fields = _gorilla_source_cache.get(name)
    if fields is None:
        field = GORILLA_SOURCES.get(name)
        if field is None and source is not None:
            for index, base in enumerate(source._superfields()):
                if index >= 16:
                    break
                field = GORILLA_SOURCES.get(str(base.Name))
                if field is not None:
                    break
        fields = (field,) if field is not None else GORILLA_FIELDS
        if len(_gorilla_source_cache) >= 64:
            _gorilla_source_cache.clear()
        _gorilla_source_cache[name] = fields
    return fields


def _gorilla_rows(depth: int, source: Any) -> tuple[Any, ...]:
    fields = _damage_source_fields(source)
    rows = []
    for field in fields:
        key = (depth,field)
        modifier = _gorilla_modifiers.get(key)
        attribute = _gorilla_attributes[field]
        if modifier is None:
            name = f"GR_GorillasDamage_{depth}"
            path = _path(attribute)
            if path is None:
                raise ValueError("Generic damage attribute unavailable")
            modifier = _find("AttributeModifier", path + ("." if ":" in path else ":") + name)
            if modifier is None:
                modifier = unrealsdk.construct_object("AttributeModifier", attribute, name, flags=int(ObjectFlags.KEEP_ALIVE))
            if modifier is None:
                raise RuntimeError("Could not create generic damage modifier")
            modifier.Type = unrealsdk.find_enum("EModifierType").MT_PostAdd
            _gorilla_modifiers[key] = modifier
        rows.append((field,attribute,modifier))
    return tuple(rows)


def _gorilla_recipient(frame: Any) -> Any | None:
    recipient, world = frame['recipient'](), frame['world']()
    if (recipient is None or world is None or recipient.bDeleteMe or world.bDeleteMe
            or recipient.WorldInfo != world):
        return None
    return recipient


def _set_gorilla_scope(frame: Any, active: bool) -> None:
    frame['added'] = False
    for field,attribute,modifier in frame['rows']:
        recipient = _gorilla_recipient(frame)
        if recipient is None or (active and frame['cancelled']):
            return
        stack = field + "ModifierStack"
        present = modifier in getattr(recipient,stack)
        if active and not present:
            before = float(getattr(recipient,field))
            if not math.isfinite(before) or before <= 0.:
                continue  # Preserve zero/negative coefficients and immunity.
            if attribute.ResolveContext(recipient) != recipient:
                raise RuntimeError("Generic damage context mismatch")
            modifier.Value = before * frame['bonus']
            frame['added'] = True  # Claim before native callbacks or partial failures.
            accepted = attribute.AddAttributeModifier(recipient,modifier,False)
            recipient = _gorilla_recipient(frame)
            if recipient is None or frame['cancelled']:
                return
            if (not accepted or modifier not in getattr(recipient,stack)
                    or not math.isclose(float(getattr(recipient,field)), before*(1.+frame['bonus']), rel_tol=1e-5, abs_tol=1e-5)):
                raise RuntimeError("Generic damage multiplier was rejected")
        elif not active and present:
            attribute.RemoveAttributeModifier(recipient,modifier,False)
            recipient = _gorilla_recipient(frame)
            if recipient is not None and modifier in getattr(recipient,stack):
                raise RuntimeError("Generic damage modifier cleanup failed")
        elif active:
            frame['added'] = True


def _cleanup_gorilla_scopes() -> None:
    for index in range(len(_gorilla_frames)-1,-1,-1):
        frame = _gorilla_frames[index]
        if frame is not None:
            frame['cancelled'], frame['parent'] = True, None
            try:
                _set_gorilla_scope(frame,False)
            except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
                _gorilla_error(exc)
        _gorilla_frames[index] = None


@hook("WillowGame.WillowDamagePipeline:AdjustDamage", Type.PRE)
def begin_gorilla_damage(_pipeline: Any, args: Any, _ret: Any, _func: Any) -> None:
    _gorilla_frames.append(None)
    if _gorilla_source_ref is None and _deathtrap_owner_ref is None and _sparkle_source_ref is None and not any(frame is not None and frame['added'] for frame in _gorilla_frames[:-1]):
        return
    frame: dict[str,Any] | None = None
    try:
        target = args.InDamagedActor
        if target is None or target.bDeleteMe:
            return
        recipient, world = getattr(target,'Controller',None), target.WorldInfo
        if recipient is None or recipient.bDeleteMe or world is None or world.bDeleteMe:
            return
        address = int(recipient._get_address())
        parent = next((item for item in reversed(_gorilla_frames[:-1])
                       if item is not None and item['added'] and item['address'] == address),None)
        frame = dict(recipient=WeakPointer(recipient),world=WeakPointer(world),address=address,
                     parent=parent,rows=(),added=False,bonus=0.,cancelled=False)
        _gorilla_frames[-1] = frame
        if parent is not None:
            _set_gorilla_scope(parent,False)
        attacker = args.InDamageInstigator
        if len(_gorilla_frames)>8 or attacker is None:
            return
        pet = getattr(attacker, 'Pawn', None)
        master = getattr(pet, 'PlayerMaster', None)
        owner = _deathtrap_owner_ref() if _deathtrap_owner_ref is not None and master is not None else None
        if owner is not None and master == owner:
            context = _context(owner)
            if context is None:
                return
            own_world, pawn, _identity = context
            action = getattr(pawn, 'MyActionSkill', None)
            if (pet is None or pet.bDeleteMe or pet.WorldInfo != own_world
                    or action is None or action.bDeleteMe or getattr(action, 'DeathTrap', None) != pet
                    or float(pet.GetHealth()) <= 0. or own_world != world or target in (pet, pawn)
                    or not math.isfinite(float(args.IncomingDamage))
                    or float(args.IncomingDamage) <= 0.
                    or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
                return
            damage_type = _pipeline.GetDamageTypeDef()
            if damage_type is None or damage_type.IsHealingDamageType():
                return
            gorillas = _gorilla_source_ref() if _gorilla_source_ref is not None else None
            rank = _damage_rank(gorillas, owner, _gorilla_definition_id)
            pony_damage = PONY_DAMAGE_PER_RANK * _effective_ranks.get(POTENT_PONY, 0)
            frame['bonus'] = ((1. + _deathtrap_bonus) * (1. + GORILLA_DAMAGE_PER_RANK*rank)
                * (1. + pony_damage)
                * (1. + _sparkle_target_bonus(owner,target,world)) - 1.)
            if frame['bonus'] <= 0.:
                return
            frame['rows'] = _gorilla_rows(len(_gorilla_frames)-1, args.InDamageSource)
            _set_gorilla_scope(frame, False)
            _set_gorilla_scope(frame, True)
            return
        source = _gorilla_source_ref() if _gorilla_source_ref is not None else None
        sparkle = _sparkle_source_ref() if _sparkle_source_ref is not None else None
        if ((source is None or source.SkillInstigator != attacker)
                and (sparkle is None or sparkle.SkillInstigator != attacker)):
            return
        context = _context(attacker)
        if context is None:
            return
        own_world, pawn, identity = context
        incoming = float(args.IncomingDamage)
        rank = _damage_rank(source,attacker,_gorilla_definition_id)
        if pawn.IsInjuredDead():
            rank = 0
        if (own_world != world or target == pawn
                or not math.isfinite(incoming) or incoming <= 0. or not callable(getattr(target,'GetOpinion',None))
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        damage_type = _pipeline.GetDamageTypeDef()
        if damage_type is None or damage_type.IsHealingDamageType():
            return
        sparkle_bonus = _sparkle_target_bonus(attacker,target,world,damage_type)
        frame['bonus'] = (1. + GORILLA_DAMAGE_PER_RANK*rank) * (1. + sparkle_bonus) - 1.
        if frame['bonus'] <= 0.:
            return
        frame['rows'] = _gorilla_rows(len(_gorilla_frames)-1,args.InDamageSource)
        _set_gorilla_scope(frame,False)
        _set_gorilla_scope(frame,True)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        if frame is not None:
            try:
                _set_gorilla_scope(frame,False)
            except (AttributeError,TypeError,ValueError,RuntimeError) as cleanup:
                _gorilla_error(cleanup)
        _gorilla_error(exc)


@hook("WillowGame.WillowDamagePipeline:AdjustDamage", Type.POST_UNCONDITIONAL)
def finish_gorilla_damage(_pipeline: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _capture_mind_hit(_pipeline, _args, _ret)
    _capture_enchantress_damage(_pipeline, _args, _ret)
    if not _gorilla_frames:
        return
    frame = _gorilla_frames.pop()
    if frame is None:
        return
    try:
        _set_gorilla_scope(frame,False)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _gorilla_error(exc)
    finally:
        parent = frame['parent']
        if parent is not None and not parent['cancelled']:
            try:
                _set_gorilla_scope(parent,True)
            except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
                _gorilla_error(exc)


def _gorilla_error(exc: Exception) -> None:
    key = "Scoped damage bonus: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_cooler() -> bool:
    global _cooler_pending, _cooler_definition_id
    definition = _find("SkillDefinition", TWENTY_PERCENT_COOLER)
    stat = _find("AttributePresentationDefinition", TWENTY_PERCENT_COOLER+":AttributePresentationDefinition_0")
    if definition is None or stat is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if len(rows) != 1 or _path(rows[0].AttributeToModify) != COOLER_ATTRIBUTE:
        raise ValueError("Unexpected 20% Cooler native effects")
    none_target = unrealsdk.find_enum("EEffectTarget").TARGET_None
    changed = rows[0].EffectTarget != none_target
    rows[0].EffectTarget = none_target  # Preview only: remove passive cooldown rate.
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(rows[0], field))
        changed |= (abs(float(value.BaseValueConstant)-COOLER_SECONDS_PER_RANK)>1e-6
                    or float(value.BaseValueScaleConstant)!=1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = COOLER_SECONDS_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(rows[0], field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    stat.Attribute, stat.Description = rows[0].AttributeToModify, "Cooldown Reduction on Critical Hit: $NUMBER$ seconds"
    stat.bDisplayAsPercentage, stat.bDisplayAsInverse, stat.bDontDisplayNumber = False, False, False
    stat.bDontDisplayPlusSign, stat.bUseCustomNumberPlacement = True, True
    stat.bEnableTextColor, stat.bValueRemappingEnabled = False, False
    stat.RoundingMode = unrealsdk.find_enum("EAttributeInitializationRounding").ATTRROUNDING_Float
    stat.FloatPrecision = 1
    stat.Prefix, stat.Suffix = "", ""
    definition.SkillEffectPresentations = [stat]
    definition.SkillDescription = "Scoring a [skill]Critical Hit[-skill] reduces [skill]Deathtrap's cooldown[-skill]."
    register_tuned_skill(TWENTY_PERCENT_COOLER)
    _cooler_definition_id = int(definition._get_address())
    _cooler_pending = False
    return True


def _reduce_cooler_cooldown(owner: Any, local: Any, captured_rank: int) -> bool:
    global _cooler_writing
    if _cooler_writing or captured_rank <= 0:
        return False
    source = _cooler_source_ref() if _cooler_source_ref is not None else None
    rank = min(captured_rank,_damage_rank(source,owner,_cooler_definition_id))
    if rank <= 0 or local[1].IsInjuredDead() or not owner.IsActionSkillCoolingDown():
        return False
    pool = owner.SkillCooldownPool.Data
    if pool is None:
        return False
    remaining, rate = float(pool.CurrentValue), float(pool.ConsumptionRate)
    if not math.isfinite(remaining) or not math.isfinite(rate) or remaining <= 0. or rate <= 0.:
        return False
    seconds = COOLER_SECONDS_PER_RANK*rank
    desired = max(0.,remaining-seconds*rate)
    _cooler_writing = True
    try:
        pool.SetCurrentValue(desired)
    finally:
        _cooler_writing = False
    return True  # Pool callbacks may invalidate the previous actor context.


def _configure_smaller() -> bool:
    global _smaller_pending
    definition = _find("SkillDefinition", SMALLER_LIGHTER_FASTER)
    if definition is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if len(rows) != 2 or {_path(row.AttributeToModify) for row in rows} != set(SMALLER_ATTRIBUTES):
        raise ValueError("Unexpected Smaller, Lighter, Faster native effects")
    changed = False
    for row in rows:
        attribute_path = _path(row.AttributeToModify)
        if attribute_path is None or attribute_path not in SMALLER_ATTRIBUTES:
            raise ValueError("Unexpected Smaller, Lighter, Faster attribute")
        coefficient = SMALLER_ATTRIBUTES[attribute_path]
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(row, field))
            changed |= (abs(float(value.BaseValueConstant)-coefficient) > 1e-6
                        or float(value.BaseValueScaleConstant) != 1.
                        or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
            value.BaseValueConstant, value.BaseValueScaleConstant = coefficient, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    register_tuned_skill(SMALLER_LIGHTER_FASTER)
    _smaller_pending = False
    return True


def _configure_preshrunk() -> bool:
    global _preshrunk_pending
    definition = _find("SkillDefinition", PRESHRUNK_CYBERPUNK)
    if definition is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if len(rows) != 1 or _path(rows[0].AttributeToModify) != ANARCHY_STACK_CAP:
        raise ValueError("Unexpected Preshrunk Cyberpunk native effects")
    changed = False
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(rows[0], field))
        changed |= (abs(float(value.BaseValueConstant)-10.) > 1e-6
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = 10., 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(rows[0], field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    register_tuned_skill(PRESHRUNK_CYBERPUNK)
    _preshrunk_pending = False
    return True


def _configure_unstoppable() -> bool:
    global _unstoppable_pending
    definition = _find("SkillDefinition", UNSTOPPABLE_FORCE)
    reload = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponReloadSpeed")
    regen = _find("ConstantAttributeValueResolver",
        "GD_Tulip_Mechromancer_Skills.Misc.Att_UnstoppableForce_ShieldRegen_PerLvl:ConstantAttributeValueResolver_0")
    presentation = _find("AttributePresentationDefinition", UNSTOPPABLE_FORCE + ":AttributePresentationDefinition_0")
    if definition is None or reload is None or regen is None or presentation is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    matches = [row for row in rows if _path(row.AttributeToModify) in
               ("D_Attributes.GameplayAttributes.FootSpeed", "D_Attributes.Weapon.WeaponReloadSpeed")]
    if len(matches) != 1:
        raise ValueError("Unexpected Unstoppable Force movement/reload effects")
    row = matches[0]
    changed = row.AttributeToModify != reload
    row.AttributeToModify = reload
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row, field))
        changed |= (not math.isclose(float(value.BaseValueConstant), -.09, abs_tol=1e-6)
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = -.09, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    if not math.isclose(float(regen.ConstantValue), .01, abs_tol=1e-6):
        regen.ConstantValue = .01
    presentation.Attribute, presentation.Description = reload, "Reload Speed: $NUMBER$"
    presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_OppositeSign
    presentation.bDisplayAsPercentage, presentation.bDisplayAsInverse = True, False
    presentation.bDontDisplayPlusSign = False
    definition.SkillDescription = ("[skill]Kill Skill[-skill]. Killing an enemy increases your [skill]Reload Speed[-skill] "
        "and causes your [skill]shield to regenerate[-skill] for a short time.")
    register_tuned_skill(UNSTOPPABLE_FORCE)
    _unstoppable_pending = False
    return True


def _configure_anarchy() -> bool:
    global _anarchy_pending, _anarchy_reload_address, _anarchy_loss_address, _anarchy_discord_ref
    definition = _find("SkillDefinition", ANARCHY)
    feedback = _find("SkillDefinition", ANARCHY + "_Feedback")
    resolver = _find("ConstantAttributeValueResolver", ANARCHY_DAMAGE + ":ConstantAttributeValueResolver_0")
    discord = _find("SkillDefinition", DISCORD)
    reload = _find("Behavior_CompareFloat", DISCORD_PROVIDER + ".Behavior_CompareFloat_481")
    loss = _find("Behavior_SimpleMath", DISCORD_PROVIDER + ".Behavior_SimpleMath_475")
    writers = [_find("Behavior_SimpleMath", DISCORD_PROVIDER + ".Behavior_SimpleMath_" + str(i))
               for i in (471, 477)]
    if (definition is None or feedback is None or resolver is None or discord is None
            or reload is None or loss is None or any(w is None for w in writers)):
        return False
    writers = [w for w in writers if w is not None]
    if float(loss.A) != -1. or any(float(w.A) != amount for w, amount in zip(writers, (1., -1.))):
        raise ValueError("Unexpected Anarchy combat/reload arithmetic")
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    caps = [row for row in rows if _path(row.AttributeToModify) == ANARCHY_STACK_CAP]
    if len(caps) != 1:
        raise ValueError("Unexpected Anarchy stack-cap effects")
    changed = False
    for field, coefficient in (("BaseModifierValue", 50.), ("PerGradeUpgrade", 0.)):
        value = copy.copy(getattr(caps[0], field))
        changed |= (abs(float(value.BaseValueConstant)-coefficient) > 1e-6
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = coefficient, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(caps[0], field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
    if abs(float(resolver.ConstantValue)-ANARCHY_GUN_DAMAGE_PER_STACK) > 1e-6:
        resolver.ConstantValue = ANARCHY_GUN_DAMAGE_PER_STACK
        changed = True
    if changed:
        _signatures.clear()
    register_tuned_skill(ANARCHY)
    register_tuned_skill(ANARCHY + "_Feedback")
    _anarchy_reload_address, _anarchy_loss_address = int(reload._get_address()), int(loss._get_address())
    _anarchy_discord_ref = WeakPointer(discord)
    _anarchy_combat_writers.clear()
    _anarchy_combat_writers.update((int(w._get_address()), amount) for w, amount in zip(writers, (1., -1.)))
    definition.SkillDescription = ("Killing an enemy or fully emptying your gun's [skill]Magazine[-skill] while in combat "
        "grants a stack of [skill]Anarchy[-skill], increasing [skill]Gun Damage[-skill] and decreasing [skill]Accuracy[-skill]. "
        "When [skill]Discord[-skill] is unavailable, premature reloads only remove stacks during combat. "
        "Stacks are quickly lost in [skill]Fight for your Life[-skill].")
    _anarchy_pending = False
    return True


def _configure_claws() -> bool:
    global _claws_pending, _claws_definition_ref, _claws_ffyl_delay_id
    definition = _find("SkillDefinition", WITH_CLAWS)
    active = _find("SkillDefinition", WITH_CLAWS + "_Active")
    resolver = _find("ConstantAttributeValueResolver", CLAWS_MELEE_PER_STACK + ":ConstantAttributeValueResolver_0")
    template = _find("AttributePresentationDefinition", WITH_CLAWS + ":AttributePresentationDefinition_0")
    ffyl_delay = _find("Behavior_Delay", DISCORD_PROVIDER + ".Behavior_Delay_487")
    if definition is None or active is None or resolver is None or template is None or ffyl_delay is None:
        return False
    rows = [row for row in definition.SkillEffectDefinitions
            if _path(row.AttributeToModify) != "D_Attributes.Weapon.WeaponSwapTimeMultiplier"]
    if not rows:
        raise ValueError("Unexpected With Claws native effects")
    presentation = _find("AttributePresentationDefinition", WITH_CLAWS + ":GR_FFYLDecayInterval")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_FFYLDecayInterval",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if presentation is None:
        return False
    presentation.Attribute = template.Attribute
    presentation.Description = "FFYL Anarchy Decay Interval: +0.35 seconds"
    presentation.bDontDisplayNumber = True
    if len(rows) != len(definition.SkillEffectDefinitions):
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    presentations = [item for item in definition.SkillEffectPresentations
                     if _path(item) != WITH_CLAWS + ":GR_WeaponSwapSpeed"]
    if presentation not in presentations:
        presentations.append(presentation)
    if list(definition.SkillEffectPresentations) != presentations:
        definition.SkillEffectPresentations = presentations
    description = ("[skill]Melee Override Skill[-skill]. While you have a stack of [skill]Anarchy[-skill], "
        "press <StringAliasMap:Action.Melee> to [skill]digistruct claws[-skill] and swipe twice at an enemy, "
        "dealing damage based on your [skill]Anarchy[-skill] stacks and [skill]restoring health[-skill]. "
        "The lower your health, the more health you gain. This attack consumes an [skill]Anarchy[-skill] stack. "
        "Anarchy stacks decay more slowly during [skill]Fight For Your Life[-skill].")
    if definition.SkillDescription != description:
        definition.SkillDescription = description
    # Both the native preview and claw damage initializer read this coefficient.
    if abs(float(resolver.ConstantValue) - .04) > 1e-6:
        resolver.ConstantValue = .04
        _signatures.clear()
    register_tuned_skill(WITH_CLAWS)
    register_tuned_skill(WITH_CLAWS + "_Active")
    _claws_definition_ref, _claws_ffyl_delay_id = WeakPointer(definition), int(ffyl_delay._get_address())
    _claws_pending = False
    return True


def _restore_claws_ffyl_delay(frame: Any) -> None:
    if frame is None:
        return
    try:
        behavior = frame['behavior']()
        if behavior is not None:
            behavior.Delay = frame['before']
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        key = "With Claws FFYL delay restore: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("GearboxFramework.Behavior_Delay:ApplyBehaviorToContext", Type.PRE)
def begin_claws_ffyl_delay(behavior: Any, args: Any, _ret: Any, _func: Any) -> None:
    _claws_ffyl_frames.append(None)
    if not _claws_ffyl_delay_id or behavior is None or int(behavior._get_address()) != _claws_ffyl_delay_id:
        return
    try:
        before = float(behavior.Delay)
        if not math.isfinite(before) or before < 0.:
            return
        parent = next((frame for frame in reversed(_claws_ffyl_frames[:-1]) if frame is not None),None)
        base = parent['base'] if parent is not None else before
        frame = dict(behavior=WeakPointer(behavior),before=before,base=base)
        _claws_ffyl_frames[-1] = frame
        behavior.Delay = base  # Nested/foreign consumers must not inherit our scope.
        definition = _claws_definition_ref() if _claws_definition_ref is not None else None
        resolved = _anarchy_local_context(args)
        if definition is None or resolved is None:
            return
        controller, local = resolved
        pawn = local[1]
        if not pawn.IsInjuredDead() and pawn.IsInjured() and int(controller.GetSkillGrade(definition)) > 0:
            behavior.Delay = base + .35
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        key = "With Claws FFYL delay: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("GearboxFramework.Behavior_Delay:ApplyBehaviorToContext", Type.POST_UNCONDITIONAL)
def finish_claws_ffyl_delay(_behavior: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _restore_claws_ffyl_delay(_claws_ffyl_frames.pop() if _claws_ffyl_frames else None)


def _deathtrap_bonus_for_stage(stage: int) -> float:
    return .15 + (1.50 - .15) * (min(90, max(1, stage)) - 1) / 89.


def _deathtrap_ability_bonus_for_stage(stage: int) -> float:
    return .40 + (3.00 - .40) * (min(90, max(1, stage)) - 1) / 89.


def _set_deathtrap_ability_scale(scale: float) -> None:
    definition = _deathtrap_ability_init_ref() if _deathtrap_ability_init_ref is not None else None
    if definition is None:
        return
    if not math.isfinite(scale) or scale <= 0.:
        raise ValueError("Invalid Deathtrap ability progression factor")
    if not math.isclose(float(definition.ValueFormula.Multiplier.BaseValueScaleConstant), scale,
                        rel_tol=1e-6, abs_tol=1e-6):
        formula = copy.copy(definition.ValueFormula)
        multiplier = copy.copy(formula.Multiplier)
        multiplier.BaseValueScaleConstant = scale
        formula.Multiplier = multiplier
        definition.ValueFormula = formula


def _configure_buck_up() -> bool:
    global _buck_pending, _buck_definition_ref
    definition = _find("SkillDefinition", BUCK_UP)
    shield = _find("AttributeDefinition", MYELIN_SHIELD)
    template = _find("AttributePresentationDefinition", BUCK_UP + ":AttributePresentationDefinition_0")
    restore_display = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponDamage")
    cooldown_display = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponPerShotAccuracyImpulse")
    if (definition is None or shield is None or template is None or restore_display is None
            or cooldown_display is None or not definition.SkillEffectDefinitions):
        return False
    rows, presentations = [], []
    specs = (("GR_ShieldCapacity", shield, .20, "Shield Capacity: $NUMBER$", True),
             ("GR_ShieldRestore", restore_display, BUCK_RESTORE_FRACTION, "Shield Restored: $NUMBER$", True),
             ("GR_RechargeCooldown", cooldown_display, BUCK_COOLDOWN, "Cooldown: $NUMBER$ seconds", False))
    for name, attribute, amount, label, percentage in specs:
        stat = _find("AttributePresentationDefinition", BUCK_UP + ":" + name)
        if stat is None:
            stat = unrealsdk.construct_object("AttributePresentationDefinition", definition, name,
                template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
        if stat is None:
            return False
        row = copy.copy(definition.SkillEffectDefinitions[0])
        row.AttributeToModify = attribute
        row.EffectTarget = (unrealsdk.find_enum("EEffectTarget").TARGET_Self if name == "GR_ShieldCapacity"
                            else unrealsdk.find_enum("EEffectTarget").TARGET_None)
        row.ModifierType = (unrealsdk.find_enum("EModifierType").MT_Scale if name == "GR_ShieldCapacity"
                            else unrealsdk.find_enum("EModifierType").MT_PostAdd)
        row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
        for field, value_amount in (("BaseModifierValue", amount), ("PerGradeUpgrade", 0.)):
            value = copy.copy(getattr(row, field))
            value.BaseValueConstant, value.BaseValueScaleConstant = value_amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
        stat.Attribute, stat.Description = attribute, label
        stat.bDisplayAsPercentage, stat.bDisplayAsInverse = percentage, False
        stat.bDontDisplayNumber, stat.bDontDisplayPlusSign = False, name != "GR_ShieldCapacity"
        stat.bUseCustomNumberPlacement, stat.bValueRemappingEnabled = True, False
        stat.bDisplayPercentAsFloat, stat.FloatPrecision = False, 0
        stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
        stat.Prefix, stat.Suffix, stat.NoConstraintText = "", "", ""
        rows.append(row)
        presentations.append(stat)
    definition.SkillEffectDefinitions, definition.SkillEffectPresentations = rows, presentations
    definition.BehaviorProviderDefinition = None
    definition.DamageEvents, definition.KillEvents = [], []
    definition.SkillDescription = ("Increases your [skill]Shield Capacity[-skill]. "
        "When your shield is depleted, instantly restores a portion of your [skill]Maximum Shield[-skill]. "
        "This effect has a cooldown.")
    register_tuned_skill(BUCK_UP)
    _buck_definition_ref = WeakPointer(definition)
    _buck_pending = False
    return True


def _buck_error(exc: Exception) -> None:
    key = "Buck Up shield recovery: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("WillowGame.WillowPawn:OnShieldDepleted", Type.POST)
def arm_buck_restore(pawn: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _buck_armed
    if _buck_definition_ref is None or pawn is None or _buck_armed is not None:
        return
    try:
        owner = pawn.Controller
        if owner is None:
            return
        local = _context(owner)
        definition = _buck_definition_ref()
        if (local is None or local[1] != pawn or definition is None or pawn.IsInjuredDead()
                or float(pawn.GetHealth()) <= 0. or int(owner.GetSkillGrade(definition)) <= 0):
            return
        key, now = int(owner._get_address()), time.monotonic()
        previous = _buck_cooldowns.get(key)
        if previous is not None and previous[0]() == owner and now < previous[1]:
            return
        _buck_armed = dict(owner=WeakPointer(owner), pawn=WeakPointer(pawn), identity=local[2], until=now+2.)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _buck_error(exc)


def _process_buck_restore(controller: Any) -> None:
    global _buck_armed
    state = _buck_armed
    if state is None or controller is None or state['owner']() != controller:
        return
    if _sterner_damage_frames or _gorilla_frames or _pony_frames or _ee_scopes:
        return  # Finish the native hit before writing to the shield pool.
    try:
        local = _context(controller)
        pawn = state['pawn']()
        definition = _buck_definition_ref() if _buck_definition_ref is not None else None
        now = time.monotonic()
        if (local is None or local[2] != state['identity'] or pawn is None or local[1] != pawn
                or definition is None or now > state['until'] or pawn.IsInjuredDead()
                or float(pawn.GetHealth()) <= 0. or int(controller.GetSkillGrade(definition)) <= 0):
            _buck_armed = None
            return
        capacity, current = float(pawn.GetMaxShieldStrength()), float(pawn.GetShieldStrength())
        _buck_armed = None
        if not math.isfinite(capacity) or not math.isfinite(current) or capacity <= 0.:
            return
        key = int(controller._get_address())
        previous = _buck_cooldowns.get(key)
        if previous is not None and previous[0]() == controller and now < previous[1]:
            return
        for stale_key, entry in tuple(_buck_cooldowns.items()):
            if entry[0]() is None or entry[1] <= now:
                _buck_cooldowns.pop(stale_key, None)
        if key not in _buck_cooldowns and len(_buck_cooldowns) >= 16:
            _buck_cooldowns.pop(next(iter(_buck_cooldowns)))
        # Reserve before the native setter, which can invoke more shield events.
        _buck_cooldowns[key] = (WeakPointer(controller), now+BUCK_COOLDOWN)
        pawn.SetShieldStrength(min(capacity, max(0., current)+capacity*BUCK_RESTORE_FRACTION))
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _buck_armed = None
        _buck_error(exc)


def _cleanup_buck_hud() -> None:
    global _buck_hud_owner_ref, _buck_hud_active
    owner = _buck_hud_owner_ref() if _buck_hud_owner_ref is not None else None
    _buck_hud_owner_ref = None
    try:
        if owner is not None and not owner.bDeleteMe:
            _hide_burn_hud(owner, buck=True)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _buck_error(exc)
    finally:
        _buck_hud_active = False


def _sync_buck_hud(controller: Any) -> None:
    global _buck_hud_owner_ref
    if not _buck_cooldowns and not _buck_hud_active:
        return
    if controller is None:
        return
    _buck_hud_owner_ref = WeakPointer(controller)
    _sync_burn_hud(controller, buck=True)


def _configure_outburst_schedule(sequence: Any, damage: Any, consume: Any, spawn: Any) -> bool:
    """Keep one native proc chain; generation is owned by the existing player tick."""
    nodes, links = sequence.BehaviorData2, sequence.ConsolidatedOutputLinkData
    if (len(nodes) != 12 or nodes[7].Behavior != damage or nodes[2].Behavior != consume
            or nodes[5].Behavior != spawn
            or _path(spawn.ParticleEffect) != OUTBURST_PARTICLE_PATH):
        raise ValueError("Unexpected Outburst proc particle graph")
    writes = []

    def one_default(index: int, targets: tuple[int, ...]) -> Any:
        packed = int(nodes[index].OutputLinks.ArrayIndexAndLength)
        start, count = (packed >> 16) & 0xffff, packed & 0xffff
        if count != 1 or start >= len(links):
            raise ValueError("Unexpected Outburst proc output range")
        link = links[start]
        bits = int(link.LinkIdAndLinkedBehavior)
        if (bits >> 24) & 0xff != 0xff:
            raise ValueError("Unexpected Outburst proc output identifier")
        if bits & 0xffffff not in targets:
            raise ValueError("Unexpected Outburst proc continuation")
        return link

    after_damage = one_default(7, (2, 5))
    one_default(5, (2,))
    old = int(after_damage.LinkIdAndLinkedBehavior)
    writes.append((after_damage, "LinkIdAndLinkedBehavior", old, (old & ~0xffffff) | 5))
    # No new native delay chain may start from activation, consumption or generation.
    for index, target in ((2, 6), (11, 2), (6, 9), (8, 6)):
        holder = nodes[index].OutputLinks
        packed = int(holder.ArrayIndexAndLength)
        count = packed & 0xffff
        if count:
            one_default(index, (target,))
        writes.append((holder, "ArrayIndexAndLength", packed, packed & ~0xffff))
    # Compare gate must have explicit outputs only: blocking its body cannot run a default continuation.
    packed = int(nodes[1].OutputLinks.ArrayIndexAndLength)
    start, count = (packed >> 16) & 0xffff, packed & 0xffff
    if count != 3 or start + count > len(links) or {
            int(links[i].LinkIdAndLinkedBehavior) & 0xffffffff for i in range(start,start+count)
            } != {6, (1 << 24) | 6, (2 << 24) | 7}:
        raise ValueError("Unexpected Outburst compare gate outputs")
    changed = []
    try:
        for obj, field, old_value, desired in writes:
            if old_value == desired:
                continue
            changed.append((obj,field,old_value))
            setattr(obj,field,desired)
            if int(getattr(obj,field)) != desired:
                raise RuntimeError("Outburst schedule edit was not retained")
    except (AttributeError,TypeError,ValueError,RuntimeError):
        for obj,field,old_value in reversed(changed):
            setattr(obj,field,old_value)
        raise
    return bool(changed)


def _configure_outburst() -> bool:
    global _outburst_pending, _outburst_cap_ref, _outburst_damage_address, _outburst_stacks_ref, _outburst_amp_ref
    global _outburst_status_shock
    global _outburst_queue_address, _outburst_generation_address
    global _outburst_compare_address, _outburst_consume_address, _outburst_particle_address, _outburst_definition_id
    definition = _find("SkillDefinition", OUTBURST)
    provider = _find("BehaviorProviderDefinition", OUTBURST_PROVIDER)
    grade = _find("InventoryAttributeDefinition", "GD_Tulip_Mechromancer_Skills.SkillGradeModifiers.InterspersedOutburst")
    delay = _find("Behavior_Delay", OUTBURST_PROVIDER + ".Behavior_Delay_308")
    consume = _find("Behavior_SimpleMath", OUTBURST_PROVIDER + ".Behavior_SimpleMath_141")
    damage = _find("Behavior_CauseDamage", OUTBURST_PROVIDER + ".Behavior_CauseDamage_35")
    spawn = _find("Behavior_SpawnParticleSystem", OUTBURST_PROVIDER + ".Behavior_SpawnParticleSystem_35")
    cap = _find("Behavior_CompareFloat", OUTBURST_PROVIDER + ".Behavior_CompareFloat_106")
    queue = _find("Behavior_SimpleMath", OUTBURST_PROVIDER + ".Behavior_SimpleMath_142")
    generation = _find("Behavior_SimpleMath", OUTBURST_PROVIDER + ".Behavior_SimpleMath_143")
    stat = _find("AttributePresentationDefinition", OUTBURST + ":AttributePresentationDefinition_0")
    stacks = _find("DesignerAttributeDefinition", "GD_Tulip_Mechromancer_Skills.Misc.Att_InterspersedOutburst_NumberOfStacks")
    damage_init = _find("AttributeInitializationDefinition", OUTBURST_DAMAGE_INIT)
    if (definition is None or provider is None or grade is None or delay is None or damage_init is None
            or consume is None or damage is None or spawn is None or cap is None or stat is None or stacks is None
            or queue is None or generation is None):
        return False
    if not provider.BehaviorSequences or not definition.SkillEffectDefinitions:
        raise ValueError("Interspersed Outburst native graph/effects missing")
    sequence = provider.BehaviorSequences[0]
    nodes = sequence.BehaviorData2
    if (len(nodes) != 12 or nodes[2].Behavior != consume or nodes[6].Behavior != delay
            or nodes[7].Behavior != damage or nodes[3].Behavior != cap or nodes[4].Behavior != queue
            or nodes[8].Behavior != generation):
        raise ValueError("Unexpected Interspersed Outburst nodes")
    links = sequence.ConsolidatedVariableLinkData
    variables = sequence.ConsolidatedLinkedVariables
    if (len(links) < 32 or len(variables) < 8
            or int(nodes[2].LinkedVariables.ArrayIndexAndLength) not in (7 << 16 | 2, 0)
            or str(links[7].PropertyName) != "A" or str(links[8].PropertyName) != "Result"
            or int(links[7].LinkedVariables.ArrayIndexAndLength) != (6 << 16 | 1)
            or int(links[8].LinkedVariables.ArrayIndexAndLength) != (8 << 16 | 1)
            or len(variables) <= 8 or int(variables[8]) != 7 or int(variables[6]) not in (5, 7)
            or str(links[16].PropertyName) != "Delay"
            or str(links[31].PropertyName) != "StatusEffectChance"
            or str(links[11].PropertyName) != "ValueB"
            or int(nodes[3].LinkedVariables.ArrayIndexAndLength) not in (10 << 16 | 2, 10 << 16 | 1)
            or int(nodes[6].LinkedVariables.ArrayIndexAndLength) not in (0, 16 << 16 | 1)
            or int(nodes[8].LinkedVariables.ArrayIndexAndLength) not in (33 << 16 | 3, 34 << 16 | 2)
            or len(links) < 36 or str(links[33].PropertyName) != "A"
            or str(links[34].PropertyName) != "B" or str(links[35].PropertyName) != "Result"
            or int(nodes[1].LinkedVariables.ArrayIndexAndLength) not in (4 << 16 | 2, 0)
            or str(links[4].PropertyName) != "ValueA" or str(links[5].PropertyName) != "ValueB"
            or str(links[30].PropertyName) != "DamageFormula"
            or int(nodes[7].LinkedVariables.ArrayIndexAndLength) not in (28 << 16 | 4, 28 << 16 | 3, 28 << 16 | 2)):
        raise ValueError("Unexpected Interspersed Outburst bindings")
    for name, behavior in (("queue", queue), ("compare", nodes[1].Behavior), ("damage", damage),
                           ("visual", spawn), ("consume", consume), ("generate", generation)):
        _outburst_native_nodes[name] = WeakPointer(behavior)
    _configure_outburst_schedule(sequence, damage, consume, spawn)
    # Preserve native damage; the ranked preview shows the priority-target bonus.
    display_path = OUTBURST + ":GR_SlagChanceDisplay"
    display = _find("AttributeDefinition", display_path)
    if display is None:
        display = unrealsdk.construct_object("AttributeDefinition", definition, "GR_SlagChanceDisplay",
            flags=int(ObjectFlags.KEEP_ALIVE))
        if display is None:
            return False
        context = unrealsdk.construct_object("NoContextNeededAttributeContextResolver", display, "GR_Context",
            flags=int(ObjectFlags.KEEP_ALIVE))
        zero = unrealsdk.construct_object("ConstantAttributeValueResolver", display, "GR_Zero",
            flags=int(ObjectFlags.KEEP_ALIVE))
        if context is None or zero is None:
            return False
        zero.ConstantValue = 0.
        display.ContextResolverChain, display.ValueResolverChain = [context], [zero]
        display.AttributeDataType = unrealsdk.find_enum("EAttributeDataType").ADT_Float
    presentation = _find("AttributePresentationDefinition", OUTBURST + ":GR_SlagChance")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_SlagChance",
            template_obj=stat, flags=int(ObjectFlags.KEEP_ALIVE))
    if presentation is None:
        return False
    presentation.Attribute = display
    presentation.Description = "Slag Chance: $NUMBER$"
    presentation.bDisplayAsPercentage = True
    presentation.bDisplayAsInverse = False
    presentation.bDontDisplayPlusSign = True
    presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    amp_path = OUTBURST + ":GR_AmpDamageDisplay"
    amp_display = _find("AttributeDefinition", amp_path)
    if amp_display is None:
        amp_display = unrealsdk.construct_object("AttributeDefinition", definition, "GR_AmpDamageDisplay",
            template_obj=display, flags=int(ObjectFlags.KEEP_ALIVE))
    amp_stat = _find("AttributePresentationDefinition", OUTBURST + ":GR_AmpDamage")
    if amp_stat is None:
        amp_stat = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_AmpDamage",
            template_obj=stat, flags=int(ObjectFlags.KEEP_ALIVE))
    amp_modifier = _find("AttributeModifier", OUTBURST + ":GR_ShotAmp")
    if amp_modifier is None:
        amp_modifier = unrealsdk.construct_object("AttributeModifier", definition, "GR_ShotAmp",
            flags=int(ObjectFlags.KEEP_ALIVE))
    if amp_display is None or amp_stat is None or amp_modifier is None:
        return False
    amp_modifier.Type = unrealsdk.find_enum("EModifierType").MT_PostAdd
    amp_stat.Attribute = amp_display
    amp_stat.Description = f"Amp Damage: $NUMBER$<br>Maximum Stacks: {OUTBURST_STACK_CAP}"
    amp_stat.bDisplayAsPercentage = True
    amp_stat.bDisplayPercentAsFloat = False
    amp_stat.bDisplayAsInverse = False
    amp_stat.bDontDisplayPlusSign = False
    amp_stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    amp_rows = [row for row in rows if _path(row.AttributeToModify) in
        ("D_Attributes.Weapon.WeaponDamage", OUTBURST + ":GR_PriorityDamageDisplay", amp_path)]
    if len(amp_rows) != 1:
        raise ValueError("Unexpected Interspersed Outburst amp preview")
    amp_row = amp_rows[0]
    none_target = unrealsdk.find_enum("EEffectTarget").TARGET_None
    amp_changed = (amp_row.AttributeToModify != amp_display or amp_row.EffectTarget != none_target
        or amp_row.GradeToStartApplyingEffect != 1 or amp_row.PerGradeUpgradeInterval != 1
        or bool(amp_row.BonusUpgradeList))
    amp_row.AttributeToModify, amp_row.EffectTarget = amp_display, none_target
    amp_row.GradeToStartApplyingEffect, amp_row.PerGradeUpgradeInterval, amp_row.BonusUpgradeList = 1, 1, []
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(amp_row,field))
        amp_changed |= (abs(float(value.BaseValueConstant) - OUTBURST_AMP_PER_RANK) > 1e-6
            or float(value.BaseValueScaleConstant) != 1.
            or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = OUTBURST_AMP_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(amp_row,field,value)
    indices = [i for i,row in enumerate(rows) if row.AttributeToModify == display]
    if len(indices) > 1:
        raise ValueError("Duplicate Interspersed Outburst preview")
    row = copy.copy(rows[indices[0]] if indices else rows[0])
    row.AttributeToModify, row.EffectTarget = display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = OUTBURST_SLAG_CHANCE_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    changed = not indices or amp_changed
    if indices:
        old = rows[indices[0]]
        changed |= any(abs(float(getattr(old,field).BaseValueConstant)-OUTBURST_SLAG_CHANCE_PER_RANK)>1e-6
            for field in ("BaseModifierValue", "PerGradeUpgrade"))
        rows[indices[0]] = row
    else:
        rows.append(row)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    presentations = list(definition.SkillEffectPresentations)
    if presentations != [amp_stat, presentation]:
        definition.SkillEffectPresentations = [amp_stat, presentation]
    # Edit scalar links in place; never copy or replace opaque VariableData.
    delay.Delay = OUTBURST_GENERATION_INTERVAL
    # One fixed stack per native generation step; retain B and Result bindings.
    generation.A = 1.
    nodes[8].LinkedVariables.ArrayIndexAndLength = 34 << 16 | 2
    nodes[3].LinkedVariables.ArrayIndexAndLength = 10 << 16 | 1  # Preserve stack ValueA; detach fixed-five ValueB.
    nodes[6].LinkedVariables.ArrayIndexAndLength = 0
    # The native consumer only signals completion; detach its counter input and output.
    nodes[2].LinkedVariables.ArrayIndexAndLength = 0
    # A paid shot can hit after its last charge has already been deducted.
    # Keep the native target/context and use the native damage of one charge.
    nodes[1].LinkedVariables.ArrayIndexAndLength = 0
    nodes[1].Behavior.ValueA, nodes[1].Behavior.ValueB = 1., 0.
    nodes[7].LinkedVariables.ArrayIndexAndLength = 28 << 16 | 2
    formula = copy.copy(damage.DamageFormula)
    formula.BaseValueConstant, formula.BaseValueAttribute = 0., None
    formula.InitializationDefinition = damage_init
    formula.BaseValueScaleConstant = OUTBURST_NATIVE_STACK_SCALE * OUTBURST_SLAG_DAMAGE_MULTIPLIER
    damage.DamageFormula = formula
    chance = copy.copy(damage.StatusEffectChance)
    chance.BaseValueConstant, chance.BaseValueAttribute = 0., grade
    chance.InitializationDefinition, chance.BaseValueScaleConstant = None, OUTBURST_SLAG_CHANCE_PER_RANK
    damage.StatusEffectChance = chance
    definition.SkillDescription = ("Not firing for a short time grants a stack of [skill]Interspersed Outburst[-skill]. "
        "Applying a [skill]Status Effect[-skill] to an enemy grants a stack; applying [skill]Electrocute[-skill] grants two. "
        "Firing consumes one stack per weapon shot. A hit from that shot deals bonus [skill]Slag Damage[-skill]. "
        "While you have stacks, shots gain [skill]Amp Damage[-skill] based on the weapon's base damage.")
    register_tuned_skill(OUTBURST)
    _outburst_cap_ref = WeakPointer(cap)
    _outburst_amp_ref = WeakPointer(amp_modifier)
    _outburst_stacks_ref, _outburst_damage_address = WeakPointer(stacks), int(damage._get_address())
    _outburst_queue_address = int(queue._get_address())
    _outburst_compare_address = int(nodes[1].Behavior._get_address())
    _outburst_consume_address = int(consume._get_address())
    _outburst_particle_address = int(spawn._get_address())
    _outburst_definition_id = int(definition._get_address())
    _outburst_generation_address = int(generation._get_address())
    _outburst_status_shock = int(unrealsdk.find_enum("EStatusEffectType").STATUS_EFFECT_Shock)
    _outburst_pending = False
    key = "Interspersed Outburst configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info(
            f"[GaigeRebalance] Interspersed Outburst: {OUTBURST_SLAG_DAMAGE_MULTIPLIER:g}x native Slag damage, "
            f"+{OUTBURST_AMP_PER_RANK:.0%} base weapon Amp Damage per effective rank while charged; "
            f"maximum {OUTBURST_STACK_CAP} stacks, {OUTBURST_INITIAL_DELAY:g}s initial / "
            f"{OUTBURST_GENERATION_INTERVAL:g}s repeat, {OUTBURST_SLAG_CHANCE_PER_RANK:.0%} Slag Chance per rank")
    return True


def _remove_outburst_amp(frame: Any) -> None:
    reference, frame['amp'] = frame['amp'], None
    if reference is None:
        return
    try:
        weapon, modifier = frame['token']['weapon'](), reference()
        if weapon is not None and modifier is not None and not weapon.bDeleteMe:
            world = weapon.WorldInfo
            if world is not None and not world.bDeleteMe:
                if not weapon.RemoveModifier(modifier, "InstantHitDamage", False):
                    raise RuntimeError("Outburst shot Amp removal was rejected")
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)


@hook("WillowGame.WillowWeapon:FireAmmunition", Type.PRE)
def begin_outburst_shot(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _outburst_fire_frames.append(None)
    frame = None
    try:
        if _outburst_source_ref is None or weapon is None or weapon.bDeleteMe or len(_outburst_fire_frames)>32:
            return
        address = int(weapon._get_address())
        if any(active is not None and (active['address'] == address or active['amp'] is not None)
               for active in _outburst_fire_frames[:-1]):
            return  # Fire/Shared/Extra wrappers belong to the outer weapon shot.
        source = _outburst_source_ref()
        owner = source.SkillInstigator if source is not None else None
        pawn = getattr(weapon,'Instigator',None)
        if owner is None or pawn is None or pawn.Controller!=owner:
            return
        function = getattr(_func, 'func', None)
        if function is not None and str(function.Name) != "FireAmmunition":
            return
        live = _outburst_live(owner)
        if live is None:
            return
        context, state, rank = live
        if context[1] != pawn or pawn.Weapon != weapon or weapon.WorldInfo != context[0]:
            return
        previous = _outburst_weapon_shots.get(address)
        attribute = _outburst_stacks_ref() if _outburst_stacks_ref is not None else None
        if not state['debits'] and attribute is not None:
            state['stock'] = _designer_value(attribute, owner)
        previous_light_launch = None
        if previous is not None and previous[0]() == weapon:
            prior = previous[1]
            previous_light_launch = prior['light_launch']
            if previous_light_launch is None:
                previous_light_launch = prior['previous_light_launch']
        stock = state['stock']
        token = dict(identity=context[2], valid=True, counted=False, weapon=WeakPointer(weapon),
            armed=stock is not None and min(stock, OUTBURST_STACK_CAP) - state['debits'] >= 1., paid=False,
            light_launch=None, previous_light_launch=previous_light_launch)
        frame = dict(address=address, token=token, executed=False, previous=previous,
            state=state, started=state['stamp'], amp=None)
        _outburst_fire_frames[-1] = frame
        if len(_outburst_weapon_shots)>=16 and address not in _outburst_weapon_shots:
            _outburst_weapon_shots.pop(next(iter(_outburst_weapon_shots)))
        _outburst_weapon_shots[address] = (WeakPointer(weapon),token)
        if token['armed'] and _outburst_amp_ref is not None:
            modifier = _outburst_amp_ref()
            if modifier is not None:
                base_damage = float(weapon.InstantHitDamageBaseValue)
                amp = base_damage * OUTBURST_AMP_PER_RANK * rank
                if math.isfinite(amp) and amp > 0.:
                    modifier.Value = amp
                    frame['amp'] = _outburst_amp_ref
                    if not weapon.AddModifier(modifier, "InstantHitDamage", False):
                        raise RuntimeError("Outburst shot Amp application was rejected")
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        if frame is not None:
            _remove_outburst_amp(frame)
        key = "Interspersed Outburst shot tracking: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("WillowGame.WillowWeapon:FireAmmunition", Type.POST)
def confirm_outburst_shot(_weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    frame = _outburst_fire_frames[-1] if _outburst_fire_frames else None
    if frame is None or frame['executed']:
        return
    frame['executed'] = True
    token, state = frame['token'], frame['state']
    if not token['valid'] or _outburst_runtime is not state:
        return
    state['next'] = max(state['next'], frame['started'] + OUTBURST_INITIAL_DELAY)
    stock = state['stock']
    if token['armed'] and stock is not None and min(stock, OUTBURST_STACK_CAP) - state['debits'] >= 1.:
        token['paid'] = True
        state['debits'] += 1


@hook("WillowGame.WillowWeapon:FireAmmunition", Type.POST_UNCONDITIONAL)
def finish_outburst_shot(_weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    frame = _outburst_fire_frames.pop() if _outburst_fire_frames else None
    if frame is None:
        return
    _remove_outburst_amp(frame)
    if frame['executed']:
        return
    frame['token']['valid'] = False
    current = _outburst_weapon_shots.get(frame['address'])
    if current is not None and current[1] is frame['token']:
        if frame['previous'] is None:
            _outburst_weapon_shots.pop(frame['address'],None)
        else:
            _outburst_weapon_shots[frame['address']] = frame['previous']


@hook("WillowGame.WillowProjectile:InitStats", Type.POST)
def bind_outburst_projectile(projectile: Any, args: Any, _ret: Any, _func: Any) -> None:
    try:
        mind = _mind_source_ref
        if (_outburst_source_ref is None and mind is None) or projectile is None or projectile.bDeleteMe:
            return
        key = int(projectile._get_address())
        mind_entry = _mind_projectiles.get(key) if mind is not None else None
        shot_entry = _outburst_projectile_shots.get(key) if _outburst_source_ref is not None else None
        bind_mind = mind is not None and (mind_entry is None or mind_entry[0]() != projectile)
        bind_shot = _outburst_source_ref is not None and (shot_entry is None or shot_entry[0]() != projectile)
        if not (bind_mind or bind_shot):
            return  # Keep the original snapshot when a live projectile is initialized again.

        parent = getattr(projectile, 'Owner', None)
        parent_key = int(parent._get_address()) if parent is not None else 0
        weapon = args.InstigatorWeapon
        if bind_mind and mind is not None:
            source = mind()
            owner = source.SkillInstigator if source is not None else None
            parent_entry = _mind_projectiles.get(parent_key)
            instigator = getattr(weapon, 'Instigator', None)
            base = None
            if owner is not None and instigator is not None and instigator.Controller == owner:
                base = getattr(weapon, 'InstantHitDamageBaseValue', None)
            if base is None and parent_entry is not None and parent_entry[0]() == parent:
                base = parent_entry[1]
            if base is not None:
                amount = float(base)
                if math.isfinite(amount) and amount > 0.:
                    if len(_mind_projectiles) >= 512 and key not in _mind_projectiles:
                        _mind_projectiles.pop(next(iter(_mind_projectiles)))
                    _mind_projectiles[key] = (WeakPointer(projectile), amount)
        if not bind_shot:
            return
        entry = _outburst_projectile_shots.get(parent_key)
        token = entry[1] if entry is not None and entry[0]() == parent else None
        if token is None:
            if weapon is None or (parent is not None and parent not in (weapon, getattr(weapon, 'Instigator', None))):
                return  # An unrecognized parent could belong to a different shot.
            token = _outburst_firing_token(weapon)
        if token is None or not token['valid']:
            return  # Never assign a late/unknown projectile to the most recent weapon shot.
        if len(_outburst_projectile_shots)>=512 and key not in _outburst_projectile_shots:
            _outburst_projectile_shots.pop(next(iter(_outburst_projectile_shots)))
        _outburst_projectile_shots[key] = (WeakPointer(projectile),token)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        key = "Interspersed Outburst shot tracking: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _outburst_firing_token(weapon: Any) -> Any:
    address = int(weapon._get_address())
    for frame in reversed(_outburst_fire_frames):
        if frame is not None and frame['address'] == address:
            token = frame['token']
            return token if token['valid'] and token['weapon']() == weapon else None
    return None


@hook("WillowGame.WillowLightProjectileManager:AddProj", Type.POST)
def record_outburst_light_launch(manager: Any, args: Any, result: Any, _func: Any) -> None:
    if not _outburst_fire_frames or manager is None:
        return
    frame = next((entry for entry in reversed(_outburst_fire_frames) if entry is not None), None)
    if frame is None:
        return
    token = frame['token']
    if token['light_launch'] is not None or not token['valid']:
        return
    try:
        pawn = args.ProjectileInstigator
        if pawn is None or pawn != manager.Owner or not 0 <= int(result) < 256:
            return
        weapon = token['weapon']()
        if weapon is not None and pawn.Weapon == weapon and pawn == weapon.Instigator:
            token['light_launch'] = float(weapon.WorldInfo.TimeSeconds)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)


def _outburst_light_hit(causer: Any, address: int, author: Any, damage_type: Any) -> Any:
    entry = _outburst_weapon_shots.get(address)
    if entry is None or entry[0]() != causer:
        return None
    token = entry[1]
    launch = token['light_launch']
    if launch is None or not token['valid'] or token['counted'] or int(author._get_address()) != token['identity'][0]:
        return None
    world = causer.WorldInfo
    if world is None or world.bDeleteMe or int(world._get_address()) != token['identity'][1]:
        return None
    now = float(world.TimeSeconds)
    previous = token['previous_light_launch']
    if not 0. <= now - launch <= OUTBURST_LIGHT_IMPACT_WINDOW:
        return None
    if previous is not None and 0. <= now - previous <= OUTBURST_LIGHT_IMPACT_WINDOW:
        return None  # This callback has a weapon, but cannot distinguish two recent launches.
    if _damage_source_fields(damage_type) == ("ReceivedBulletDamageModifier",):
        return token
    return None


@hook("WillowGame.WillowWeapon:ProcessInstantHitBullet", Type.PRE)
def begin_outburst_bullet(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _outburst_bullet_frames.append(None)
    if _outburst_source_ref is None or weapon is None or len(_outburst_bullet_frames)>32:
        return
    try:
        token = _outburst_firing_token(weapon)
        if token is not None:
            impact = getattr(_args, 'Impact', None)
            target = getattr(impact, 'HitActor', None) if impact is not None else None
            if target is not None:
                _outburst_bullet_frames[-1] = dict(token=token, target=WeakPointer(target))
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _outburst_scheduler_error(exc)


@hook("WillowGame.WillowWeapon:ProcessInstantHitBullet", Type.POST_UNCONDITIONAL)
def finish_outburst_bullet(_weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    if _outburst_bullet_frames:
        _outburst_bullet_frames.pop()


def _begin_outburst_hit(target: Any, args: Any) -> None:
    _outburst_hit_frames.append(None)
    try:
        if _outburst_source_ref is None:
            return
        causer, author = getattr(args,'DamageCauser',None), getattr(args,'InstigatedBy',None)
        if author is None or target is None:
            return
        address = int(causer._get_address()) if causer is not None else 0
        entry = _outburst_projectile_shots.get(address)
        token = entry[1] if entry is not None and entry[0]() == causer else None
        if token is None and _outburst_bullet_frames:
            bullet = _outburst_bullet_frames[-1]
            if bullet is not None and bullet['target']() == target:
                token = bullet['token']
        if token is None and causer is not None:
            token = _outburst_firing_token(causer)
            if token is None:
                token = _outburst_light_hit(causer, address, author, getattr(args, 'DamageType', None))
        if token is None:
            return
        if (not token['valid'] or int(author._get_address())!=token['identity'][0]
                or target.bDeleteMe or target.WorldInfo is None
                or int(target.WorldInfo._get_address())!=token['identity'][1]):
            return
        _outburst_hit_frames[-1] = dict(token=token,target=WeakPointer(target))
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        key = "Interspersed Outburst shot tracking: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _outburst_scheduler_error(exc: Exception) -> None:
    key = "Outburst scheduler: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _outburst_node_matches(behavior: Any, address: int, role: str, *, actual: int | None = None) -> bool:
    if behavior is None:
        return False
    if address:
        return (int(behavior._get_address()) if actual is None else actual) == address
    # The native graph can outlive the Python runtime state during travel/reset.
    reference = _outburst_native_nodes.get(role)
    return reference is not None and reference() == behavior


def _outburst_live(owner: Any) -> tuple[Any, Any, int] | None:
    global _outburst_runtime
    source = _outburst_source_ref() if _outburst_source_ref is not None else None
    rank = _damage_rank(source,owner,_outburst_definition_id)
    if rank <= 0:
        return None
    local = _context(owner,local_verified=True)
    if local is None or local[1].IsInjuredDead():
        return None
    now = float(local[0].TimeSeconds)
    if not math.isfinite(now):
        return None
    state: dict[str, Any] | None = _outburst_runtime
    if state is None or state['identity'] != local[2] or now < state['stamp']:
        state = dict(identity=local[2],owner=WeakPointer(owner),stamp=now,
            next=now+OUTBURST_INITIAL_DELAY,proc=None,status_next=0.,stock=None,debits=0)
        _outburst_runtime = state
    state['stamp'] = now
    packet = state['proc']
    if packet is not None and now >= packet['until']:
        state['proc'] = None
    return local,state,rank


def _outburst_status_snapshot(component: Any, definition: Any, owner: Any, pawn: Any) -> dict[Any, int]:
    result: dict[Any, int] = {}
    for effect in component.ActiveStatusEffects:
        if effect.StatusEffectDefinition != definition or effect.EventInstigator not in (owner,pawn):
            continue
        duration, elapsed = float(effect.Duration), float(effect.TotalElapsedTime)
        if not math.isfinite(duration+elapsed) or (not definition.bIsInfiniteDuration and elapsed >= duration):
            continue
        region = effect.HitRegion
        key = (int(effect.EventInstigator._get_address()),int(region._get_address()) if region is not None else 0,duration,elapsed)
        result[key] = result.get(key,0)+1
    return result


def _begin_outburst_status(component: Any, args: Any) -> None:
    if not _outburst_status_frames:
        _outburst_status_ledger.clear()
    _outburst_status_frames.append(None)
    if _outburst_source_ref is None or component is None or args is None:
        return
    try:
        source = _outburst_source_ref()
        owner = source.SkillInstigator if source is not None else None
        local = _context(owner)
        if local is None or _damage_rank(source,owner,_outburst_definition_id) <= 0 or local[1].IsInjuredDead():
            return
        world,pawn,identity = local
        state = _outburst_runtime
        now = float(world.TimeSeconds)
        if (state is not None and state['identity'] == identity
                and state['stamp'] <= now < state['status_next']):
            return  # Shared per-player cooldown, before scanning status instances.
        author = args.InstigatedBy
        if author is None and args.bIsFromSpreading:
            author = getattr(args.SpreadSource,'EventInstigator',None)
        if author is None and args.DamageCauser is not None:
            resolve = getattr(args.DamageCauser,'GetControllerResponsibleForDamage',None)
            if callable(resolve):
                author = resolve()
        definition, target = args.StatusEffectDefinition, component.OwnerTarget
        if (author not in (owner,pawn) or definition is None or target is None or target == pawn or target.bDeleteMe
                or target.WorldInfo != world or not callable(getattr(target,'GetOpinion',None))
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        key = (identity,int(component._get_address()),int(definition._get_address()))
        ledger = _outburst_status_ledger.get(key)
        if ledger is None:
            ledger = dict(before=_outburst_status_snapshot(component,definition,owner,pawn),credited={})
            _outburst_status_ledger[key] = ledger
        _outburst_status_frames[-1] = dict(owner=WeakPointer(owner),component=WeakPointer(component),
            definition=WeakPointer(definition),identity=identity,ledger=ledger,
            gain=2 if int(definition.StatusEffectType) == _outburst_status_shock else 1)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _outburst_scheduler_error(exc)


def _finish_outburst_status() -> None:
    global _outburst_status_pending
    frame = _outburst_status_frames.pop() if _outburst_status_frames else None
    try:
        if frame is None:
            return
        owner,component,definition = frame['owner'](),frame['component'](),frame['definition']()
        live = _outburst_live(owner)
        if live is None or live[0][2] != frame['identity'] or component is None or definition is None:
            return
        local,state,rank = live
        now = float(local[0].TimeSeconds)
        if now < state['status_next']:
            return  # Recheck after nested native status callbacks.
        target = component.OwnerTarget
        if target is None or target.bDeleteMe or target.WorldInfo != local[0]:
            return
        after = _outburst_status_snapshot(component,definition,owner,local[1])
        ledger = frame['ledger'];confirmed = 0
        for key,count in after.items():
            delta = max(0,count-ledger['before'].get(key,0))
            confirmed += max(0,delta-ledger['credited'].get(key,0))
            ledger['credited'][key] = max(delta,ledger['credited'].get(key,0))
        if confirmed <= 0:
            return
        state['status_next'] = now + OUTBURST_STATUS_COOLDOWN
        pending = _outburst_status_pending
        if pending is None or pending['identity'] != local[2]:
            pending = dict(owner=WeakPointer(owner),identity=local[2],amount=0)
            _outburst_status_pending = pending
        pending['amount'] = min(OUTBURST_STACK_CAP,pending['amount']+frame['gain'])
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _outburst_scheduler_error(exc)
    finally:
        if not _outburst_status_frames:
            _outburst_status_ledger.clear()


def _process_outburst_generation(controller: Any) -> None:
    global _outburst_status_pending
    if _outburst_source_ref is None or _outburst_stacks_ref is None:
        return
    try:
        source = _outburst_source_ref()
        if source is None or source.SkillInstigator != controller:
            return
        state = _outburst_runtime
        world = getattr(controller,'WorldInfo',None)
        if world is None:
            return
        now = float(world.TimeSeconds)
        pending = _outburst_status_pending
        if (pending is None and state is not None and state['owner']() == controller
                and state['identity'][1] == int(world._get_address())
                and not state['debits'] and state['stamp'] <= now < state['next']):
            return  # No designer reads/writes, skill scan or timer allocation before due.
        live = _outburst_live(controller)
        if live is None:
            return
        local,state,rank = live
        extra = 0
        if pending is not None and pending['owner']() == controller:
            _outburst_status_pending = None
            if pending['identity'] == local[2]:
                extra = pending['amount']
        due = now >= state['next']
        debits = state['debits']
        if not due and extra <= 0 and not debits:
            return
        if due:
            state['next'] = now + OUTBURST_GENERATION_INTERVAL  # Claim before native notifications.
        attribute = _outburst_stacks_ref()
        if attribute is None:
            return
        current = state['stock'] if debits else _designer_value(attribute, controller)
        if current is None:
            return
        capped = min(current, OUTBURST_STACK_CAP)
        desired = min(float(OUTBURST_STACK_CAP), max(0., capped - debits) + extra + float(due))
        state['debits'] = 0
        state['stock'] = desired
        if math.isclose(current,desired,abs_tol=1e-5):
            return
        accepted = attribute.SetAttributeBaseValue(controller,desired,False)
        if accepted is False:
            state['stock'] = None
            raise RuntimeError("Outburst stack update was rejected")
        owner = state['owner']()
        if _outburst_runtime is not state or owner is None or _outburst_stacks_ref is None or _outburst_stacks_ref() != attribute:
            return
        context = _context(owner,local_verified=True)
        if context is None or context[2] != state['identity']:
            return
        if not math.isclose(_designer_value(attribute,owner),desired,abs_tol=1e-4):
            state['stock'] = None
            raise RuntimeError("Outburst native stack value did not match the scheduled write")
        message = "Outburst shot debit verified" if debits else "Outburst single generation clock verified"
        if message not in _reported:
            _reported.add(message)
            unrealsdk.logging.info(f"[GaigeRebalance] {message}: {current:g} -> {desired:g}, shots debited={debits}")
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _outburst_scheduler_error(exc)


def _outburst_proc(args: Any, phase: str) -> Any:
    state = _outburst_runtime
    if state is None:
        return None
    packet = state['proc']
    if packet is None or packet['phase'] != phase:
        return None
    owner, source = state['owner'](), packet['source']()
    current_source = _outburst_source_ref() if _outburst_source_ref is not None else None
    if (owner is None or owner.bDeleteMe or source is None or current_source != source
            or getattr(args, 'SelfObject', None) != source or not packet['token']['valid']):
        return None
    world, pawn = owner.WorldInfo, owner.Pawn
    if (world is None or world.bDeleteMe or pawn is None or pawn.bDeleteMe or pawn.IsInjuredDead()
            or (int(world._get_address()), int(pawn._get_address())) != state['identity'][1:]):
        return None
    now = float(world.TimeSeconds)
    if not math.isfinite(now) or not packet['start'] <= now < packet['until']:
        return None
    return packet, owner, source


def _admit_outburst_queue(args: Any) -> bool:
    try:
        frame = _outburst_hit_frames[-1] if _outburst_hit_frames else None
        if frame is None:
            return False  # An unmatched impact must never borrow a different shot's token.
        token = frame['token']
        if not token['valid'] or not token['armed'] or token['counted']:
            return False
        source = _outburst_source_ref() if _outburst_source_ref is not None else None
        owner = source.SkillInstigator if source is not None else None
        if source is None or owner is None or getattr(args, 'SelfObject', None) != source:
            return False
        live = _outburst_live(owner)
        if live is None:
            return False
        local, state, _rank = live
        if (args.ContextObject not in (source, owner, local[1]) or local[2] != token['identity']
                or state['proc'] is not None):
            return False
        target = frame['target']()
        if target is None:
            return False
        target_controller = getattr(target, 'Controller', None)
        now = float(local[0].TimeSeconds)
        token['counted'] = True
        state['proc'] = dict(hit=frame, token=token, source=WeakPointer(source), target=frame['target'],
            target_controller=WeakPointer(target_controller) if target_controller is not None else None,
            phase='queued', start=now, until=now + OUTBURST_PROC_TIMEOUT, visual_seen=False)
        return True
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)
        return False


@hook("WillowGame.Behavior_CompareFloat:ApplyBehaviorToContext", Type.PRE)
def gate_outburst_compare(behavior: Any, args: Any, _ret: Any, _func: Any) -> Any:
    if not _outburst_node_matches(behavior, _outburst_compare_address, 'compare'):
        return None
    try:
        proc = _outburst_proc(args, 'queued')
        if proc is not None:
            packet, owner, source = proc
            frame = _outburst_hit_frames[-1] if _outburst_hit_frames else None
            if frame is packet['hit'] and args.ContextObject in (source, owner, owner.Pawn):
                packet['phase'] = 'ready'
                return None
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)
    return Block  # The comparator has no default output.


def _finish_outburst_proc(args: Any) -> None:
    try:
        proc = _outburst_proc(args, 'damaged')
        state = _outburst_runtime
        if proc is not None and state is not None:
            _packet, owner, source = proc
            if args.ContextObject in (source, owner, owner.Pawn):
                state['proc'] = None
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)


@hook("WillowGame.Behavior_SpawnParticleSystem:ApplyBehaviorToContext", Type.PRE)
def limit_outburst_visual(behavior: Any, args: Any, _ret: Any, _func: Any) -> Any:
    global _outburst_visual_next, _outburst_visual_unobserved_until
    if not _outburst_node_matches(behavior, _outburst_particle_address, 'visual'):
        return None
    _outburst_visual_frames.append(False)
    try:
        proc = _outburst_proc(args, 'damaged')
        if proc is None:
            return Block
        packet, owner, _source = proc
        target_ref = packet['target_controller']
        target_controller = target_ref() if target_ref is not None else None
        if (packet['visual_seen'] or args.ContextObject is None
                or args.ContextObject not in (packet['target'](), target_controller)):
            return Block
        packet['visual_seen'] = True
        weapon = packet['token']['weapon']()
        if weapon is None or weapon.bDeleteMe or owner.Pawn.Weapon != weapon:
            return Block  # Do not attach a visual carried over from a different equipped weapon.
        now = time.monotonic()
        if now < max(_outburst_visual_next, _outburst_visual_unobserved_until):
            return Block
        emitter = _outburst_visual_emitter() if _outburst_visual_emitter is not None else None
        if (emitter is not None and emitter.bIsActive and not emitter.bWasCompleted
                and _path(emitter.Template) == OUTBURST_PARTICLE_PATH):
            return Block
        _outburst_visual_next = now + OUTBURST_VISUAL_INTERVAL
        _outburst_visual_unobserved_until = now + OUTBURST_VISUAL_FALLBACK
        _outburst_visual_frames[-1] = True
        return None
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)
        return Block


@hook("WillowGame.Behavior_SpawnParticleSystem:ApplyBehaviorToContext", Type.POST_UNCONDITIONAL)
def finish_outburst_visual(behavior: Any, _args: Any, _ret: Any, _func: Any) -> None:
    if _outburst_visual_frames and _outburst_node_matches(behavior, _outburst_particle_address, 'visual'):
        _outburst_visual_frames.pop()


@hook("Engine.ParticleSystemComponent:ActivateSystem", Type.POST)
def observe_outburst_emitter(component: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _outburst_visual_emitter, _outburst_visual_unobserved_until
    if not _outburst_visual_frames or not _outburst_visual_frames[-1] or component is None:
        return
    try:
        if component.bIsActive and not component.bWasCompleted and _path(component.Template) == OUTBURST_PARTICLE_PATH:
            _outburst_visual_emitter = WeakPointer(component)
            _outburst_visual_unobserved_until = 0.
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _outburst_scheduler_error(exc)


def _update_outburst_cap() -> None:
    cap = _outburst_cap_ref() if _outburst_cap_ref is not None else None
    if cap is None:
        return
    limit = float(OUTBURST_STACK_CAP)
    if float(cap.ValueB) != limit:
        cap.ValueB = limit


def _configure_typecast() -> bool:
    global _typecast_pending, _typecast_definition_id, _typecast_stack_ref, _typecast_cap_ref, _typecast_rational_ref
    main = _find("SkillDefinition", TYPECAST)
    rational = _find("SkillDefinition", RATIONAL_ANARCHIST)
    stacks = _find("DesignerAttributeDefinition", "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_NumberOfStacks")
    cap = _find("DesignerAttributeDefinition", ANARCHY_STACK_CAP)
    stat = _find("AttributePresentationDefinition", TYPECAST + ":AttributePresentationDefinition_0")
    writers = [_find("Behavior_SimpleMath", DISCORD_PROVIDER + ".Behavior_SimpleMath_" + str(i))
               for i in (465, 467, 474)]
    if main is None or rational is None or stacks is None or cap is None or stat is None or any(w is None for w in writers):
        return False
    rows = [copy.copy(row) for row in main.SkillEffectDefinitions]
    if len(rows)!=1 or _path(rows[0].AttributeToModify)!=TYPECAST_CHANCE:
        raise ValueError("Unexpected Typecast Iconoclast chance effect")
    # Disable the old native extra-stack roll; the same row remains a rank preview.
    # This prevents native extra stacks from being processed a second time.
    changed = rows[0].EffectTarget != unrealsdk.find_enum("EEffectTarget").TARGET_None
    rows[0].EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(rows[0],field))
        changed |= (abs(float(value.BaseValueConstant)-.07)>1e-6 or float(value.BaseValueScaleConstant)!=1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = .07, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(rows[0],field,value)
    if changed:
        main.SkillEffectDefinitions = rows
        _signatures.clear()
    stat.Description = "Third Anarchy Stack Chance: $NUMBER$"
    stat.bDisplayAsPercentage, stat.bDisplayAsInverse = True, False
    main.SkillDescription = ("Whenever you gain a stack of [skill]Anarchy[-skill], you gain a guaranteed second stack "
        "and have a chance to gain a third. Bonus stacks do not trigger this effect again.")
    register_tuned_skill(TYPECAST)
    _typecast_definition_id = int(main._get_address())
    _typecast_stack_ref, _typecast_cap_ref = WeakPointer(stacks), WeakPointer(cap)
    _typecast_rational_ref = WeakPointer(rational)
    _typecast_writers.clear()
    _typecast_writers.update(int(w._get_address()) for w in writers if w is not None)
    _typecast_pending = False
    key = "Typecast Iconoclast configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Typecast Iconoclast configured: guaranteed second Anarchy stack, 7% third-stack chance per effective rank; cap and recursion guards enabled")
    return True


def _anarchy_local_context(args: Any) -> Any:
    source = getattr(args, "SelfObject", None)
    context = getattr(args, "ContextObject", None)
    if _path(getattr(source, "Definition", None)) != ANARCHY:
        source = context
    owner = (source.SkillInstigator if source is not None and _path(getattr(source, "Definition", None)) == ANARCHY
             else getattr(context, "Controller", None) or context)
    local = _context(owner)
    return (owner, local) if local is not None else None


@hook("WillowGame.Behavior_CompareFloat:ApplyBehaviorToContext", Type.PRE)
def latch_anarchy_reload(behavior: Any, args: Any, _ret: Any, _func: Any) -> None:
    global _anarchy_reload_state
    if not _anarchy_reload_address or behavior is None or int(behavior._get_address()) != _anarchy_reload_address:
        return
    # Observe the manual-reload entry without blocking its Discord toggle paths.
    try:
        resolved = _anarchy_local_context(args)
        if resolved is None:
            return
        _anarchy_reload_state = None
        discord = _anarchy_discord_ref() if _anarchy_discord_ref is not None else None
        if discord is None:
            return
        owner, local = resolved
        if local[1].IsInjuredDead():
            return
        combat = _anarchy_combat_state
        fighting = combat is not None and combat[0] == local[2] and combat[1] > 0.
        # Read the current native rank once per reload, avoiding a stale COM snapshot.
        protect = not fighting and int(owner.GetSkillGrade(discord)) <= 0
        _anarchy_reload_state = (local[2], protect)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _anarchy_reload_error(exc)


def _anarchy_reload_error(exc: Exception) -> None:
    key = "Anarchy reload/combat: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _designer_value(attribute: Any, owner: Any) -> float:
    value = attribute.GetValue(owner)
    result = float(value[0] if isinstance(value, tuple) else value)
    if not math.isfinite(result):
        raise ValueError("Invalid Anarchy attribute value")
    return result


@hook("WillowGame.Behavior_SimpleMath:ApplyBehaviorToContext", Type.PRE)
def begin_typecast_gain(behavior: Any, args: Any, _ret: Any, _func: Any) -> Any:
    _typecast_frames.append(None)
    if not (_anarchy_loss_address or _outburst_native_nodes or _typecast_source_ref):
        return None
    address = int(behavior._get_address()) if behavior is not None else 0
    if behavior is not None and address and _anarchy_loss_address:
        if address in _anarchy_combat_writers or address == _anarchy_loss_address:
            try:
                resolved = _anarchy_local_context(args)
                if resolved is None:
                    return None
                owner, local = resolved
                if address == _anarchy_loss_address:
                    state = _anarchy_reload_state
                    if (state is not None and state[0] == local[2] and state[1]
                            and not local[1].IsInjuredDead()):
                        return Block
                else:
                    # The graph supplies the current native combat counter in B.
                    count = float(behavior.B) + _anarchy_combat_writers[address]
                    if math.isfinite(count):
                        _typecast_frames[-1] = dict(kind="anarchy_combat", owner=WeakPointer(owner),
                            identity=local[2], count=max(0., count))
            except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
                _anarchy_reload_error(exc)
            return None
    if _outburst_node_matches(behavior, _outburst_generation_address, 'generate', actual=address):
        return Block  # No native generation body or output loop remains in the configured graph.
    if _outburst_node_matches(behavior, _outburst_consume_address, 'consume', actual=address):
        _finish_outburst_proc(args)
        return Block  # Charges are counted from primary fire, never by a pellet or visual continuation.
    if _outburst_node_matches(behavior, _outburst_queue_address, 'queue', actual=address):
        if not _admit_outburst_queue(args):
            return Block
        return None
    if (_typecast_adding or _typecast_source_ref is None or not address
            or address not in _typecast_writers or len(_typecast_frames)>32):
        return
    try:
        source = _typecast_source_ref()
        if source is None:
            return
        owner = source.SkillInstigator
        if owner is None or _damage_rank(source,owner,_typecast_definition_id)<=0:
            return
        context = _context(owner)
        if context is None:
            return
        _world, pawn, identity = context
        event_source = getattr(args,"SelfObject",None)
        if (args.ContextObject not in (owner,pawn)
                and (event_source is None or getattr(event_source,"SkillInstigator",None)!=owner
                     or _path(getattr(event_source,"Definition",None))!=ANARCHY)):
            return
        stacks = _typecast_stack_ref() if _typecast_stack_ref is not None else None
        if stacks is None:
            return
        _typecast_frames[-1] = dict(owner=WeakPointer(owner),identity=identity,
            before=_designer_value(stacks,owner),rank=int(source.Grade),
            behavior=address,published=False)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _typecast_error(exc)


@hook("WillowGame.Behavior_SimpleMath:ApplyBehaviorToContext", Type.POST_UNCONDITIONAL)
def finish_typecast_gain(_behavior: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _anarchy_combat_state
    if not _typecast_frames:
        return
    frame = _typecast_frames.pop()
    if frame is not None and frame.get("kind") == "anarchy_combat":
        try:
            local = _context(frame['owner']())
            if local is not None and local[2] == frame['identity']:
                _anarchy_combat_state = (local[2], frame['count'])
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            _anarchy_reload_error(exc)
        return


@hook("WillowGame.Behavior_SimpleMath:PublishBehaviorOutput", Type.PRE)
def publish_typecast_gain(behavior: Any, args: Any, _ret: Any, func: Any) -> Any:
    global _typecast_adding
    frame = _typecast_frames[-1] if _typecast_frames else None
    if (_typecast_adding or frame is None or frame.get('kind') == 'anarchy_combat'
            or frame.get('published') or behavior is None
            or int(behavior._get_address()) != frame.get('behavior')):
        return None
    invoked = False
    try:
        owner = frame['owner']()
        local = _context(owner)
        source = _typecast_source_ref() if _typecast_source_ref is not None else None
        cap = _typecast_cap_ref() if _typecast_cap_ref is not None else None
        rank = _damage_rank(source,owner,_typecast_definition_id)
        if local is None or local[2] != frame['identity'] or rank <= 0 or cap is None:
            return None
        result = float(args.Result)
        if not math.isfinite(result) or not math.isclose(result-frame['before'],1.,rel_tol=0.,abs_tol=1e-5):
            return None  # Preserve bulk grants, losses and non-stack calculations.
        if math.isclose(frame['before'],0.,rel_tol=0.,abs_tol=1e-5):
            rational = _typecast_rational_ref() if _typecast_rational_ref is not None else None
            if rational is not None and int(owner.GetSkillGrade(rational)) > 0:
                # The following native branch expects the first ordinary stack.
                # Let Rational replace it with 25 before Typecast changes anything.
                frame['published'] = True
                return None
        maximum = max(0.,_designer_value(cap,owner))
        if result >= maximum:
            return None
        extra = 1 + int(random.random() < min(1.,.07*min(rank,frame['rank'])))
        desired = min(maximum,result+extra)
        frame['published'] = True  # Claim before any native publication callbacks.
        _typecast_adding = True
        try:
            with unrealsdk.hooks.prevent_hooking_direct_calls():
                invoked = True
                output = func(Result=desired, KernelInfo=args.KernelInfo)
        finally:
            _typecast_adding = False
        return Block, output
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _typecast_error(exc)
        return Block if invoked else None  # Never replay an already-invoked publication.


def _typecast_error(exc: Exception) -> None:
    key = "Typecast Iconoclast: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_elemental_passives() -> bool:
    global _elemental_passives_pending
    specs = (
        ("GD_Tulip_Mechromancer_Skills.LittleBigTrouble.OneTwoBoom", WIRES_ATTRIBUTES, .15, "Shock Damage"),
        (THE_STARE, STATUS_CHANCE_ATTRIBUTES, STARE_STATUS_CHANCE, "Status Effect Chance"),
    )
    prepared = []
    for path, paths, amount, label in specs:
        definition = _find("SkillDefinition", path)
        attributes = [_find("AttributeDefinition", p) for p in paths]
        source = _find("SkillDefinition", MORE_PEP) if path == THE_STARE else definition
        template = _find("AttributePresentationDefinition",
                         (MORE_PEP if path == THE_STARE else path) + ":AttributePresentationDefinition_0")
        if definition is None or source is None or template is None or any(a is None for a in attributes):
            return False
        source_rows = list(source.SkillEffectDefinitions)
        if not source_rows:
            raise ValueError("Deathtrap upgrade effect template missing")
        modifier_types = {}
        for attribute in attributes:
            if path == THE_STARE:
                native_row = next((row for row in source_rows if row.AttributeToModify == attribute), None)
                if native_row is None:
                    return False
                modifier_types[_path(attribute)] = (native_row, native_row.ModifierType)
            else:
                modifier_types[_path(attribute)] = (source_rows[0], unrealsdk.find_enum("EModifierType").MT_Scale)
        prepared.append((path, definition, attributes, amount, label, template, modifier_types))
    for path, definition, attributes, amount, label, template, modifier_types in prepared:
        rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
        changed = False
        if path == THE_STARE:
            kept = [row for row in rows if _path(row.AttributeToModify) != STARE_OLD_DOT_ATTRIBUTE]
            changed = len(kept) != len(rows)
            rows = kept
        for attribute in attributes:
            matches = [i for i,row in enumerate(rows) if row.AttributeToModify == attribute]
            if len(matches)>1:
                raise ValueError("Duplicate elemental passive effect")
            effect_template, modifier_type = modifier_types[_path(attribute)]
            row = copy.copy(rows[matches[0]] if matches else effect_template)
            old_target, old_type = row.EffectTarget, row.ModifierType
            row.AttributeToModify = attribute
            row.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_Self
            row.ModifierType = modifier_type
            row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
            changed |= not matches or old_target != row.EffectTarget or old_type != row.ModifierType
            for field, coefficient in (("BaseModifierValue", amount), ("PerGradeUpgrade", 0.)):
                value = copy.copy(getattr(row,field))
                changed |= (float(value.BaseValueConstant)!=coefficient or float(value.BaseValueScaleConstant)!=1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
                value.BaseValueConstant, value.BaseValueScaleConstant = coefficient, 1.
                value.BaseValueAttribute = value.InitializationDefinition = None
                setattr(row,field,value)
            if matches:
                rows[matches[0]] = row
            else:
                rows.append(row)
        name = "GR_StatusEffectChance" if path == THE_STARE else "GR_ElementalDamage"
        presentation = _find("AttributePresentationDefinition", path + ":" + name)
        if presentation is None:
            presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, name,
                template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
        if presentation is None:
            return False
        presentation.Attribute, presentation.Description = attributes[0], label + ": $NUMBER$"
        presentation.bDisplayAsPercentage, presentation.bDisplayAsInverse = True, False
        presentation.bDontDisplayNumber, presentation.bDontDisplayPlusSign = False, False
        presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
        if changed:
            definition.SkillEffectDefinitions = rows
            _signatures.clear()
        presentations = list(definition.SkillEffectPresentations)
        desired = presentations
        description = str(definition.SkillDescription)
        if path == THE_STARE:
            desired = [row for row in desired if _path(row.Attribute) != STARE_OLD_DOT_ATTRIBUTE]
            legacy = (" When you apply [skill]Slag[-skill], [skill]Ignite[-skill], or [skill]Corrosion[-skill] to an enemy, "
                      "you also [skill]Electrocute[-skill] it using the triggering effect's base damage.")
            description = description.removesuffix(legacy).removesuffix(
                " Also increases your [skill]Status Effect Damage[-skill].")
        if presentation not in desired:
            desired = [*desired, presentation]
        if desired != presentations:
            definition.SkillEffectPresentations = desired
        suffix = " Also increases your [skill]" + label + "[-skill]."
        if not description.endswith(suffix):
            definition.SkillDescription = description + suffix
        register_tuned_skill(path)
    _elemental_passives_pending = False
    return True


def _configure_robot_rampage() -> bool:
    global _robot_pending, _robot_definition_ref, _robot_anarchy_ref
    definition = _find("SkillDefinition", ROBOT_RAMPAGE)
    anarchy = _find("SkillDefinition", ANARCHY)
    if definition is None or anarchy is None:
        return False
    # Both native Frenzy definitions already use melee/roid initialization and
    # melee damage sources. Do not apply their melee multiplier a second time.
    definition.SkillDescription = (
        "[skill]Deathtrap Ability[-skill]. Deathtrap lashes out with a flurry of melee attacks. "
        "Summoning Deathtrap grants a stack of [skill]Anarchy[-skill].")
    _robot_definition_ref, _robot_anarchy_ref = WeakPointer(definition), WeakPointer(anarchy)
    _robot_pending = False
    return True


@hook("WillowGame.DeathtrapActionSkill:OnActionSkillStarted", Type.POST)
def begin_robot_summon(action: Any, args: Any, _ret: Any, _func: Any) -> None:
    global _robot_summon_pending
    if action is None or _robot_definition_ref is None:
        return
    controller = getattr(args, "TheController", None)
    context = _context(controller)
    if context is None or context[1].MyActionSkill != action:
        return
    _robot_summon_pending = (WeakPointer(action), WeakPointer(controller), time.monotonic()+5.)
    _finish_robot_summon(controller)


def _finish_robot_summon(controller: Any) -> None:
    global _robot_summon_pending, _robot_summon_seen
    pending = _robot_summon_pending
    if pending is None or pending[1]() != controller:
        return
    try:
        action = pending[0]()
        context = _context(controller)
        if (time.monotonic() > pending[2] or context is None or action is None
                or action.bDeleteMe or context[1].MyActionSkill != action):
            _robot_summon_pending = None
            return
        pet = _pony_pet(controller, context[1], context[0])
        if pet is None:
            return  # Spawn can complete after the native start callback.
        seen = _robot_summon_seen
        if seen is not None and seen[0]() == action and seen[1]() == pet:
            _robot_summon_pending = None
            return
        definition = _robot_definition_ref() if _robot_definition_ref is not None else None
        anarchy = _robot_anarchy_ref() if _robot_anarchy_ref is not None else None
        if definition is None or anarchy is None or int(controller.GetSkillGrade(definition)) <= 0:
            _robot_summon_pending = None
            return
        manager = controller.GetSkillManager()
        if manager is None or manager.bUpdatingSkills:
            return
        active = unrealsdk.find_enum("ESkillState").SKILL_Active
        skill = next((skill for skill in tuple(manager.ActiveSkills)
            if skill is not None and skill.Definition == anarchy
            and skill.SkillInstigator == controller and skill.SkillState == active), None)
        if skill is None:
            return
        handle = skill.GetBehaviorConsumerHandle()
        # Claim before publication: callbacks must never award a second gain.
        _robot_summon_pending = None
        _robot_summon_seen = (WeakPointer(action), WeakPointer(pet))
        # Dispatch only Anarchy's own native gain graph. No global kill event,
        # kill skills, XP or manual stack writes. Rational/Typecast keep ownership.
        anarchy.OnKilledEnemy(SpecializedEventName="Killed Enemy", SkillInstigator=controller,
            Enemy=None, bWasCrit=False, HealthDamageDone=0., ShieldDamageDone=0.,
            ExcessDamageDone=0., ConsumerHandle=handle)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _robot_summon_pending = None
        key = "Robot Rampage summon: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_deathtrap_attacks() -> bool:
    global _deathtrap_attacks_pending, _deathtrap_ability_init_ref
    owner = _find("SkillDefinition", UPSHOT_ROBOT)
    native = _find("AttributeInitializationDefinition", DEATHTRAP_MELEE_INIT)
    melee = _find("AttributeDefinition", "D_Attributes.DamageSourceModifiers.InstigatedMeleeDamageModifier")
    stare = _find("Behavior_FireBeam", DEATHTRAP_STARE)
    boom = _find("Behavior_AIThrowProjectileAtTarget", DEATHTRAP_BOOM)
    if owner is None or native is None or melee is None or stare is None or boom is None:
        return False
    private_path = UPSHOT_ROBOT + ":GR_DeathtrapAbilityDamage"
    desired = _find("AttributeInitializationDefinition", private_path)
    rows = [copy.copy(row) for row in boom.ChildProjectileBaseValues]
    payloads = [row for row in rows if _path(row.Attribute) in (
        "D_Attributes.Projectile.ProjectileDamage", "D_Attributes.Projectile.ProjectileStatusEffectDamage")]
    if len(payloads) != 2 or len({_path(row.Attribute) for row in payloads}) != 2:
        raise ValueError("Unexpected One Two Boom damage payloads")
    values = [stare.DamagePerSecondFormula, *(row.BaseValue for row in payloads)]
    if any(_path(value.InitializationDefinition) not in (DEATHTRAP_BASE_INIT, private_path) for value in values):
        raise ValueError("Unexpected Deathtrap ability damage initializer")
    # The original melee initializer supplies level damage and the native flat
    # melee/roid contribution. Wrap it once in the pet's melee multiplier.
    # Keep Skill/Grenade source classes: downstream elemental/general bonuses
    # and the separate level progression still run in their original context.
    if desired is None:
        desired = unrealsdk.construct_object("AttributeInitializationDefinition", owner, "GR_DeathtrapAbilityDamage",
            template_obj=native, flags=int(ObjectFlags.KEEP_ALIVE))
    if desired is None:
        return False
    formula = copy.copy(native.ValueFormula)
    formula.bEnabled = True
    for field, constant, attribute, initializer in (
            ("Multiplier", 0., melee, None), ("Level", 0., None, native),
            ("Power", 1., None, None), ("Offset", 0., None, None)):
        value = copy.copy(getattr(formula, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = constant, 1.
        value.BaseValueAttribute, value.InitializationDefinition = attribute, initializer
        setattr(formula, field, value)
    if (not desired.ValueFormula.bEnabled
            or desired.ValueFormula.Multiplier.BaseValueAttribute != melee
            or desired.ValueFormula.Level.InitializationDefinition != native
            or float(desired.ValueFormula.Offset.BaseValueConstant) != 0.
            or desired.ValueFormula.Offset.BaseValueAttribute is not None):
        desired.ValueFormula = formula
    for behavior, field in ((stare, "DamagePerSecondFormula"),):
        value = copy.copy(getattr(behavior, field))
        if value.InitializationDefinition != desired:
            value.InitializationDefinition = desired
            setattr(behavior, field, value)
    changed = False
    for row in payloads:
        value = copy.copy(row.BaseValue)
        if value.InitializationDefinition != desired:
            value.InitializationDefinition = desired
            row.BaseValue = value
            changed = True
    if changed:
        boom.ChildProjectileBaseValues = rows
    _deathtrap_ability_init_ref = WeakPointer(desired)
    _deathtrap_attacks_pending = False
    key = "Deathtrap ability damage inheritance"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] The Stare and One Two Boom inherit Deathtrap melee damage bonuses; native damage types and level scaling preserved")
    return True


def _configure_clap_rescue() -> bool:
    global _clap_pending, _clap_definition_ref
    definition = _find("SkillDefinition", EXPLOSIVE_CLAP)
    stat = _find("AttributePresentationDefinition", EXPLOSIVE_CLAP + ":AttributePresentationDefinition_0")
    display = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponPerShotAccuracyImpulse")
    if definition is None or stat is None or display is None or not definition.SkillEffectDefinitions:
        return False
    row = copy.copy(definition.SkillEffectDefinitions[0])
    # Preserve the native no-target preview channel; it never modifies a weapon.
    row.AttributeToModify, row.EffectTarget = display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    for field, amount in (("BaseModifierValue",HELPING_HAND_COOLDOWN),("PerGradeUpgrade",0.)):
        value = copy.copy(getattr(row,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row,field,value)
    definition.SkillEffectDefinitions, definition.SkillEffectPresentations = [row], [stat]
    definition.BehaviorProviderDefinition = None
    definition.DamageEvents, definition.KillEvents = [], []
    definition.SkillName = "Helping Hand"
    definition.SkillDescription = ("While [skill]Deathtrap[-skill] is active, you regenerate [skill]Health[-skill]. "
        "Entering [skill]Fight for Your Life[-skill] while he is active ends his duration, starts his cooldown "
        "and [skill]revives you[-skill].")
    stat.Attribute = display
    stat.Description = ("Rescue Cooldown: $NUMBER$ seconds<br>"
        f"Health Regeneration: {HELPING_HAND_HEALTH_PER_SECOND:.0%} of Max Health per second")
    stat.bDisplayAsPercentage, stat.bDontDisplayPlusSign, stat.bDisplayAsInverse = False, True, False
    stat.bDontDisplayNumber, stat.bUseCustomNumberPlacement = False, True
    stat.bValueRemappingEnabled, stat.bEnableTextColor = False, False
    stat.Prefix, stat.Suffix, stat.NoConstraintText = "", "", ""
    register_tuned_skill(EXPLOSIVE_CLAP)
    _clap_definition_ref = WeakPointer(definition)
    _clap_pending = False
    return True


@hook("WillowGame.SkillExpressionEvaluator:Evaluate", Type.PRE)
def suppress_original_clap(evaluator: Any, _args: Any, _ret: Any, _func: Any) -> Any:
    definition = _clap_definition_ref() if _clap_definition_ref is not None else None
    buck = _buck_definition_ref() if _buck_definition_ref is not None else None
    if evaluator is not None and ((definition is not None and evaluator.Skill == definition)
                                  or (buck is not None and evaluator.Skill == buck)):
        return Block, False  # Neither replaced skill grants its former Deathtrap action.
    return None


def _cleanup_clap_hud() -> None:
    global _clap_hud_owner_ref, _clap_hud_active
    owner = _clap_hud_owner_ref() if _clap_hud_owner_ref is not None else None
    _clap_hud_owner_ref = None
    try:
        if owner is not None and not owner.bDeleteMe:
            _hide_burn_hud(owner, cooldown=True)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _clap_error(exc)
    finally:
        _clap_hud_active = False


def _sync_clap_hud(controller: Any) -> None:
    global _clap_hud_owner_ref
    if not _clap_cooldowns and not _clap_hud_active:
        return
    _clap_hud_owner_ref = WeakPointer(controller)
    _sync_burn_hud(controller, cooldown=True)


def _clap_error(exc: Exception) -> None:
    key = "Helping Hand rescue: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("WillowGame.WillowPlayerPawn:SetupPlayerInjuredState", Type.POST)
def arm_clap_rescue(pawn: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _clap_armed
    if _clap_definition_ref is None or pawn is None:
        return
    try:
        owner = pawn.Controller
        if owner is None:
            return
        local = _context(owner)
        definition = _clap_definition_ref()
        if (local is None or local[1] != pawn or pawn.IsInjuredDead() or definition is None
                or int(owner.GetSkillGrade(definition)) <= 0):
            return
        key = int(owner._get_address())
        previous = _clap_cooldowns.get(key)
        if previous is not None and previous[0]() == owner and time.monotonic() < previous[1]:
            return
        action = pawn.MyActionSkill
        pet = _pony_pet(owner,pawn,local[0])
        if action is None or action.bDeleteMe or pet is None or not pawn.IsActionSkillRunning():
            return
        _clap_armed = dict(owner=WeakPointer(owner),pawn=WeakPointer(pawn),action=WeakPointer(action),
            pet=WeakPointer(pet),identity=local[2],until=time.monotonic()+2.)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _clap_error(exc)


def _process_clap_rescue(controller: Any) -> None:
    global _clap_armed
    state = _clap_armed
    if state is None or state['owner']() != controller:
        return
    now = time.monotonic()
    if now > state['until']:
        _clap_armed = None
        if state.get('phase'):
            _clap_error(RuntimeError("Rescue transition timed out in phase " + state['phase']))
        return
    if _gorilla_frames or _pony_frames or _ee_scopes or _mind_frames:
        return
    try:
        local = _context(controller)
        pawn = state['pawn']()
        if (local is None or local[2] != state['identity'] or pawn is None or local[1] != pawn
                or pawn.IsInjuredDead()):
            _clap_armed = None
            return
        phase = state.get('phase')
        if not pawn.IsInjured():
            _clap_armed = None
            return
        manager = controller.GetSkillManager()
        if manager is None or getattr(manager, "bUpdatingSkills", False):
            return
        if phase == 'confirm':
            return  # Native recovery may finish asynchronously; never repeat it.
        if phase == 'expire':
            root = state['root']()
            active = unrealsdk.find_enum("ESkillState").SKILL_Active
            if (root is not None and root.SkillState == active) or pawn.IsActionSkillRunning():
                return
            state['phase'] = 'revive'
            return  # Give native action teardown a separate tick to settle.
        if phase == 'revive':
            if pawn.IsActionSkillRunning():
                _clap_armed = None
                return
            state.update(phase='confirm', until=now+2.)
            pawn.SetSecondWindReason(unrealsdk.find_enum("ESecondWindReason").ESECONDWIND_AutoRevive)
            pawn = state['pawn']()
            current = _context(controller)
            if (_clap_armed is not state or pawn is None or current is None
                    or current[2] != state['identity'] or current[1] != pawn
                    or pawn.IsInjuredDead() or not pawn.IsInjured()):
                if _clap_armed is state:
                    _clap_armed = None
                return
            pawn.RejuvenateFromInjured()
            return  # Confirm on a later tick; do not inspect a transitional pawn.
        action, pet = state['action'](), state['pet']()
        definition = _clap_definition_ref() if _clap_definition_ref is not None else None
        if (definition is None or int(controller.GetSkillGrade(definition)) <= 0
                or action is None or action.bDeleteMe or pawn.MyActionSkill != action
                or pet is None or _pony_pet(controller,pawn,local[0]) != pet or not pawn.IsActionSkillRunning()):
            _clap_armed = None
            return
        active_state = unrealsdk.find_enum("ESkillState").SKILL_Active
        roots = [skill for skill in tuple(manager.ActiveSkills)
            if skill is not None and skill.SkillInstigator == controller
            and skill.SkillState == active_state and skill.Definition is not None
            and _path(skill.Definition) == "GD_Tulip_Mechromancer_Skills.Action.Skill_DeathTrap"]
        if len(roots) != 1:
            raise RuntimeError("Active Deathtrap skill not uniquely identified; rescue cancelled")
        root = roots[0]
        duration, world_time = float(root.Duration), float(local[0].TimeSeconds)
        if not math.isfinite(duration) or duration <= 0. or not math.isfinite(world_time):
            raise RuntimeError("Invalid Deathtrap duration; rescue cancelled")
        key = int(controller._get_address())
        previous = _clap_cooldowns.get(key)
        if previous is not None and previous[0]() == controller and now < previous[1]:
            _clap_armed = None
            return
        if len(_clap_cooldowns) >= 4 and key not in _clap_cooldowns:
            _clap_cooldowns.pop(next(iter(_clap_cooldowns)))
        _clap_cooldowns[key] = (WeakPointer(controller),now+HELPING_HAND_COOLDOWN)
        state.update(phase='expire',root=WeakPointer(root),until=now+5.)
        # Consume only this live instance's remaining time. Let the native skill
        # tick own teardown/HUD/cooldown; never force DeactivateSkill or EndActionSkill.
        root.StartTime = world_time-duration-.1
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        if _clap_armed is state:
            _clap_armed = None
        _clap_error(exc)


def _update_helping_hand_regeneration(controller: Any, context: tuple[Any, Any, tuple[int, int, int]]) -> None:
    """Sample on the existing maintenance interval and accrue only across a live summon."""
    global _clap_regen_sample
    previous = _clap_regen_sample
    _clap_regen_sample = None
    definition = _clap_definition_ref() if _clap_definition_ref is not None else None
    if definition is None:
        return
    world, pawn, identity = context
    if (not pawn.IsActionSkillRunning() or pawn.IsInjured() or pawn.IsInjuredDead()
            or int(controller.GetSkillGrade(definition)) <= 0):
        return
    pet = _pony_pet(controller, pawn, world, require_damageable=False)
    if pet is None:
        return
    now = float(world.TimeSeconds)
    if not math.isfinite(now):
        return
    pet_address = int(pet._get_address())
    _clap_regen_sample = (identity, pet_address, now)
    if previous is None or previous[0] != identity or previous[1] != pet_address:
        return
    elapsed = now - previous[2]
    if elapsed <= 0. or elapsed > 2. * REFRESH_INTERVAL:
        return  # Do not catch up after a long interruption or a reset game clock.
    health, maximum = float(pawn.GetHealth()), float(pawn.GetMaxHealth())
    if math.isfinite(health) and math.isfinite(maximum) and 0. < health < maximum:
        pawn.SetHealth(min(maximum, health + maximum * HELPING_HAND_HEALTH_PER_SECOND * elapsed))


def _configure_deathtrap() -> bool:
    global _deathtrap_pending
    owner = _find("SkillDefinition", UPSHOT_ROBOT)
    cooldown = _find("ConstantAttributeValueResolver",
        "GD_Tulip_Mechromancer_Skills.Action.Cooldown_DeathTrap:ConstantAttributeValueResolver_0")
    if owner is None or cooldown is None:
        return False
    attributes = _received_damage_attributes(owner)
    if attributes is None:
        return False
    _gorilla_attributes.update(attributes)
    if not math.isclose(float(cooldown.ConstantValue), 40., abs_tol=1e-6):
        cooldown.ConstantValue = 40.
    _deathtrap_pending = False
    return True


def _refresh_deathtrap_scaling(controller: Any, context: Any) -> None:
    global _deathtrap_owner_ref, _deathtrap_bonus
    if _deathtrap_pending:
        return
    stage_reader = getattr(context[1], 'GetGameStage', None)
    if not callable(stage_reader):
        return
    stage = int(cast(int, stage_reader()))
    base_bonus = _deathtrap_bonus_for_stage(stage)
    # These attacks already pass through the shared pet damage scope.
    # Replace its progression, rather than multiplying both curves together.
    ratio = (1. + _deathtrap_ability_bonus_for_stage(stage)) / (1. + base_bonus)
    _set_deathtrap_ability_scale(ratio)
    _deathtrap_bonus = base_bonus
    _deathtrap_owner_ref = WeakPointer(controller)


def _configure_death_from_above() -> bool:
    global _dfa_pending
    definition = _find("SkillDefinition", DEATH_FROM_ABOVE)
    nth = _find("SkillDefinition", "GD_Tulip_Mechromancer_Skills.EmbraceChaos.TheNthDegree")
    branch = _find("SkillTreeBranchDefinition", ORDERED_CHAOS_BRANCH)
    attribute = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponDamage")
    stacks = _find("DesignerAttributeDefinition", "GD_Tulip_Mechromancer_Skills.Misc.Att_Anarchy_NumberOfStacks")
    display = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponClipSize")
    stat = _find("AttributePresentationDefinition", DEATH_FROM_ABOVE + ":AttributePresentationDefinition_0")
    if (definition is None or nth is None or branch is None or attribute is None
            or stacks is None or display is None or stat is None):
        return False
    if not definition.SkillEffectDefinitions:
        raise ValueError("Death From Above effect template missing")
    tiers = [copy.copy(tier) for tier in branch.Tiers]
    if len(tiers)!=6 or len(tiers[3].Skills)!=2 or len(tiers[4].Skills)!=1:
        raise ValueError("Unexpected Death From Above / The Nth Degree tier layout")
    current = (_path(tiers[3].Skills[1]),_path(tiers[4].Skills[0]))
    original = (DEATH_FROM_ABOVE,_path(nth))
    desired = (_path(nth),DEATH_FROM_ABOVE)
    if current not in (original,desired):
        raise ValueError("Death From Above / The Nth Degree positions changed externally")
    row = copy.copy(definition.SkillEffectDefinitions[0])
    row.AttributeToModify, row.EffectTarget = attribute, unrealsdk.find_enum("EEffectTarget").TARGET_Self
    row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
    row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
    for field in ("BaseModifierValue","PerGradeUpgrade"):
        value = copy.copy(getattr(row,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = 0., ANARCHY_GUN_DAMAGE_PER_STACK * DFA_ANARCHY_BONUS_PER_RANK
        value.BaseValueAttribute, value.InitializationDefinition = stacks, None
        setattr(row,field,value)
    # Separate presentation-only key retains a per-rank/per-stack preview.
    preview = copy.copy(row)
    preview.AttributeToModify, preview.EffectTarget = display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    for field in ("BaseModifierValue","PerGradeUpgrade"):
        value = copy.copy(getattr(preview,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = DFA_ANARCHY_BONUS_PER_RANK, 1.
        value.BaseValueAttribute, value.InitializationDefinition = None, None
        setattr(preview,field,value)
    expected = [row,preview]
    old = list(definition.SkillEffectDefinitions)
    if (len(old)!=2 or any(_layout(a)!=_layout(b) or any(
            not _same_duration(getattr(a,f),getattr(b,f)) for f in ("BaseModifierValue","PerGradeUpgrade"))
            for a,b in zip(old,expected))):
        definition.SkillEffectDefinitions = expected
        _signatures.clear()
    definition.bAutoUpdateContexts, definition.SkillEffectUpdateIterval = True, .25
    definition.SkillEffectPresentations = [stat]
    definition.DamageEvents, definition.KillEvents = [], []
    definition.BehaviorProviderDefinition = None
    definition.TrackedActiveSkill, definition.TrackedActiveSkills, definition.CustomStackCount = None, [], None
    stat.Attribute = display
    stat.Description = "Anarchy Gun Damage Bonus: $NUMBER$"
    stat.bDisplayAsPercentage, stat.bDisplayPercentAsFloat, stat.FloatPrecision = True, True, 1
    stat.bDisplayAsInverse, stat.bDontDisplayPlusSign = False, False
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    definition.SkillDescription = "Increases the [skill]Gun Damage[-skill] bonus granted by [skill]Anarchy[-skill]."
    if current != desired:
        left, right = list(tiers[3].Skills), list(tiers[4].Skills)
        left[1], right[0] = nth, definition
        tiers[3].Skills, tiers[4].Skills = left, right
        branch.Tiers = tiers
        if (_path(branch.Tiers[3].Skills[1]),_path(branch.Tiers[4].Skills[0])) != desired:
            raise RuntimeError("Death From Above / The Nth Degree swap did not persist")
    register_tuned_skill(DEATH_FROM_ABOVE)
    _dfa_pending = False
    return True


def _configure_storm() -> bool:
    global _storm_pending, _mind_helper_ref, _mind_definition_id
    definition = _find("SkillDefinition", SHOCK_STORM)
    attribute = _find("AttributeDefinition", DISCORD_CRITICAL_ATTRIBUTE)
    stat = _find("AttributePresentationDefinition", SHOCK_STORM + ":AttributePresentationDefinition_0")
    if definition is None or attribute is None or stat is None or not definition.SkillEffectDefinitions:
        return False
    melee = _find("AttributeDefinition", "D_Attributes.GameplayAttributes.PlayerMeleeCriticalHitBonus")
    if melee is None:
        if not attribute.ValueResolverChain:
            return False
        melee = _find("AttributeDefinition", SHOCK_STORM + ":GR_MeleeCriticalBonus")
        if melee is None:
            melee = unrealsdk.construct_object("AttributeDefinition", definition, "GR_MeleeCriticalBonus",
                template_obj=attribute, flags=int(ObjectFlags.KEEP_ALIVE))
        resolver = _find("ObjectPropertyAttributeValueResolver", SHOCK_STORM + ":GR_MeleeCriticalBonus:GR_Value")
        if resolver is None and melee is not None:
            resolver = unrealsdk.construct_object("ObjectPropertyAttributeValueResolver", melee, "GR_Value",
                template_obj=attribute.ValueResolverChain[0], flags=int(ObjectFlags.KEEP_ALIVE))
        if melee is None or resolver is None:
            return False
        resolver.PropertyName, resolver.CachedProperty = "CurrentMeleeCriticalHitBonus", None
        melee.ValueResolverChain = [resolver]
    helper = _find("SkillDefinition", SHOCK_STORM + ":GR_MindShockBuff")
    if helper is None:
        helper = unrealsdk.construct_object("SkillDefinition", definition, "GR_MindShockBuff",
            template_obj=definition, flags=int(ObjectFlags.KEEP_ALIVE))
    if helper is None:
        return False
    row = copy.copy(definition.SkillEffectDefinitions[0])
    row.AttributeToModify, row.EffectTarget = attribute, unrealsdk.find_enum("EEffectTarget").TARGET_Self
    row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
    row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = .03, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row,field,value)
    melee_row = copy.copy(row);melee_row.AttributeToModify = melee
    helper.SkillEffectDefinitions = [row, melee_row]
    helper.SkillEffectPresentations, helper.DamageEvents, helper.KillEvents, helper.TrackedActiveSkills = [], [], [], []
    helper.BehaviorProviderDefinition = helper.TrackedActiveSkill = helper.CustomStackCount = helper.ActionSkillArchetype = None
    helper.bSubjectToGradeRules, helper.MaxGrade, helper.InitialDuration = False, 1, 10.
    helper.DurationType = unrealsdk.find_enum("EEffectDurationType").DURATION_Timed
    helper.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Untracked
    preview = copy.copy(row);preview.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
    chance_attribute = _find("AttributeDefinition", MIND_SHOCK_CHANCE_ATTRIBUTE)
    chance_stat = _find("AttributePresentationDefinition", SHOCK_STORM + ":GR_ElectrocuteChance")
    if chance_attribute is not None and chance_stat is None:
        chance_stat = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElectrocuteChance",
            template_obj=stat, flags=int(ObjectFlags.KEEP_ALIVE))
    previews, presentations = [preview], [stat]
    if chance_attribute is not None and chance_stat is not None:
        chance = copy.copy(preview)
        chance.AttributeToModify = chance_attribute
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(chance, field))
            value.BaseValueConstant = MIND_SHOCK_CHANCE_PER_RANK
            setattr(chance, field, value)
        chance_stat.Attribute = chance_attribute
        chance_stat.Description = "Electrocute Chance on Gun Critical Hit: $NUMBER$"
        chance_stat.bDisplayAsPercentage, chance_stat.bDisplayPercentAsFloat = True, False
        chance_stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
        previews.append(chance)
        presentations.append(chance_stat)
    definition.SkillEffectDefinitions = previews
    definition.KillEvents, definition.DamageEvents = [], []
    definition.BehaviorProviderDefinition = None
    definition.SkillName = "Mind Shock"
    definition.SkillDescription = ("Scoring a [skill]Critical Hit[-skill] grants stacking [skill]Critical Hit Damage[-skill]. "
        "Further critical hits refresh the duration. Gun critical hits can also [skill]Electrocute[-skill] "
        "enemies using the weapon's base damage.")
    stat.Attribute = attribute
    stat.Description = "Critical Hit Damage per Stack: $NUMBER$<br>Maximum Stacks: 3<br>Duration: 10 seconds"
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    stat.bDisplayAsPercentage, stat.bDisplayPercentAsFloat, stat.FloatPrecision = True, True, 1
    stat.bDisplayAsInverse, stat.bDontDisplayPlusSign = False, False
    definition.SkillEffectPresentations = presentations
    register_tuned_skill(SHOCK_STORM)
    _mind_helper_ref, _mind_definition_id = WeakPointer(helper), int(definition._get_address())
    _storm_pending = False
    key = "Mind Shock configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Mind Shock: critical hits grant 3% gun/melee critical damage per rank per stack; maximum 3 stacks, 10 seconds")
    return True


def _mind_error(exc: Exception) -> None:
    key = "Mind Shock: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _cleanup_mind() -> None:
    global _mind_state
    state, _mind_state = _mind_state, None
    if state is None:
        return
    try:
        owner = state['owner']()
        local = _context(owner)
        helper = _mind_helper_ref() if _mind_helper_ref is not None else None
        if local is None or local[2] != state['identity'] or helper is None:
            return
        _hide_burn_hud(owner, mind=True)
        owner = state['owner']()
        if owner is not None and not owner.bDeleteMe:
            manager = owner.GetSkillManager()
            if manager is not None:
                manager.DeactivateSkill(owner, helper)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _mind_error(exc)


def _begin_mind_hit(target: Any, args: Any) -> None:
    _mind_frames.append(None)
    if (_mind_source_ref is None and _cooler_source_ref is None) or _ee_scopes or len(_mind_frames)>32:
        return
    try:
        source = _mind_source_ref() if _mind_source_ref is not None else None
        owner = getattr(args,"InstigatedBy",None)
        if owner is None:
            return
        mind_rank = _damage_rank(source,owner,_mind_definition_id)
        cooler = _cooler_source_ref() if _cooler_source_ref is not None else None
        cooler_rank = _damage_rank(cooler,owner,_cooler_definition_id)
        if mind_rank <= 0 and cooler_rank <= 0:
            return
        local = _context(owner)
        if (local is None or target is None or target.bDeleteMe or target.WorldInfo!=local[0]
                or int(target.GetOpinion(local[1]))!=int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        _mind_frames[-1] = dict(owner=WeakPointer(owner), identity=local[2], target=WeakPointer(target), confirmed=False,
            mind_rank=mind_rank, cooler_rank=cooler_rank, causer=getattr(args, "DamageCauser", None), shock=None)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _mind_error(exc)


def _capture_mind_hit(pipeline: Any, args: Any, summary: Any) -> None:
    frame = _mind_frames[-1] if _mind_frames else None
    if frame is None or frame['confirmed'] or summary is None or not getattr(summary,"bWasCrit",False):
        return
    try:
        if args.InDamagedActor!=frame['target']() or args.InDamageInstigator!=frame['owner']():
            return
        kind = pipeline.GetDamageTypeDef()
        health, shield = float(summary.FinalDamage), float(summary.DamageDealtToShields)
        if kind is not None and not kind.IsHealingDamageType():
            frame['confirmed'] = health>=0. and shield>=0. and math.isfinite(health+shield) and health+shield>0.
        causer = frame['causer']
        source = getattr(args, "InDamageSource", None)
        if (frame['confirmed'] and frame['mind_rank'] > 0 and causer is not None and source is not None
                and _damage_source_fields(source) in (("ReceivedBulletDamageModifier",), ("ReceivedRocketDamageModifier",))):
            base = getattr(causer, 'InstantHitDamageBaseValue', None)
            if base is None:
                entry = _mind_projectiles.get(int(causer._get_address()))
                if entry is not None and entry[0]() == causer:
                    base = entry[1]
            if (base is not None and math.isfinite(float(base)) and float(base) > 0.
                    and random.random() < min(1., MIND_SHOCK_CHANCE_PER_RANK * frame['mind_rank'])):
                frame['shock'] = (float(base), WeakPointer(source))
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _mind_error(exc)


def _finish_mind_hit() -> None:
    frame = _mind_frames.pop() if _mind_frames else None
    if frame is None or not frame['confirmed']:
        return
    try:
        owner = frame['owner']()
        local = _context(owner)
        if local is not None and local[2]==frame['identity']:
            if _reduce_cooler_cooldown(owner,local,frame['cooler_rank']):
                owner = frame['owner']()
                local = _context(owner)
                if local is None or local[2]!=frame['identity']:
                    return
            if frame['mind_rank'] > 0:
                if frame['shock'] is not None and len(_mind_shock_queue) < 32:
                    base, damage_source = frame['shock']
                    _mind_shock_queue.append(dict(owner=frame['owner'], target=frame['target'],
                        identity=local[2], until=float(local[0].TimeSeconds) + 1., base=base, damage_source=damage_source))
                _grant_mind(owner,local)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _mind_error(exc)


def _grant_mind(owner: Any, local: Any) -> None:
    global _mind_state
    source = _mind_source_ref() if _mind_source_ref is not None else None
    helper = _mind_helper_ref() if _mind_helper_ref is not None else None
    rank = _damage_rank(source,owner,_mind_definition_id)
    now = float(local[0].TimeSeconds)
    if rank<=0 or helper is None or not math.isfinite(now):
        return
    state = _mind_state
    if state is None or state['identity']!=local[2] or now>=state['expires']:
        state = dict(identity=local[2],owner=WeakPointer(owner),stacks=0,expires=now+10.,
            skill=lambda:None,pending=False,queued=False,pending_until=0.)
        _mind_state = state
    state['stacks'], state['expires'] = min(3,state['stacks']+1), now+10.
    if state['pending'] and now<state['pending_until']:
        return
    live = state['skill']()
    if live is not None and live.SkillState==unrealsdk.find_enum("ESkillState").SKILL_Active:
        if not math.isclose(float(live.StartTime),now,abs_tol=1e-6):
            live.StartTime = now
        if int(live.Grade)!=rank*state['stacks']:
            live.UpdateGrade(rank*state['stacks'])
        return
    state['queued'] = True
    manager = owner.GetSkillManager()
    if manager is not None and not manager.bUpdatingSkills:
        _sync_mind(owner,manager,tuple(manager.ActiveSkills),local[2])


def _sync_mind(owner: Any, manager: Any, skills: Any, identity: Any) -> bool:
    global _mind_state
    state = _mind_state
    if state is None:
        return False
    helper = _mind_helper_ref() if _mind_helper_ref is not None else None
    source = _mind_source_ref() if _mind_source_ref is not None else None
    rank = _damage_rank(source,owner,_mind_definition_id)
    now = float(owner.WorldInfo.TimeSeconds)
    if helper is None or state['identity']!=identity or rank<=0 or now>=state['expires']:
        _cleanup_mind()
        return True
    live = next((skill for skill in skills if skill.Definition==helper and skill.SkillInstigator==owner
                 and skill.SkillState==unrealsdk.find_enum("ESkillState").SKILL_Active),None)
    if live is not None:
        state['skill'], state['pending'], state['queued'] = WeakPointer(live), False, False
        if float(live.Duration)!=10.:
            live.Duration = 10.
        if not math.isclose(float(live.StartTime),state['expires']-10.,abs_tol=1e-6):
            live.StartTime = state['expires']-10.
        if int(live.Grade)!=rank*state['stacks']:
            live.UpdateGrade(rank*state['stacks'])
            return True
        return False
    if state['pending'] and now<state['pending_until']:
        return False
    state['pending'], state['queued'], state['pending_until'] = True, False, now+2.
    helper.InitialDuration = max(.001,state['expires']-now)
    if manager.ActivateSkill(owner,helper,None,rank*state['stacks']) is False:
        if _mind_state is state:
            _mind_state = None
        raise RuntimeError("Mind Shock activation rejected")
    if _mind_state is not state:
        return True
    owner = state['owner']()
    local = _context(owner)
    if owner is None or local is None or local[2]!=identity:
        return True
    fresh = owner.GetSkillManager()
    if fresh is not None:
        live = next((s for s in fresh.ActiveSkills if s.Definition==helper and s.SkillInstigator==owner),None)
        if live is not None:
            state['skill'], state['pending'] = WeakPointer(live), False
            live.Duration, live.StartTime = 10., state['expires']-10.
            if int(live.Grade)!=rank*state['stacks']:
                live.UpdateGrade(rank*state['stacks'])
    return True  # Activation invalidates the snapshot; reconcile on a fresh pass.


def _configure_android() -> bool:
    global _android_pending, _android_helper_ref, _android_definition_id, _android_reconcile
    definition = _find("SkillDefinition", ANNOYED_ANDROID)
    foot = _find("AttributeDefinition", ANDROID_FOOT_SPEED)
    template = _find("AttributePresentationDefinition", ANNOYED_ANDROID + ":AttributePresentationDefinition_0")
    swap = _find("AttributeDefinition", WEAPON_SWAP_ATTRIBUTE)
    stacks = _find("DesignerAttributeDefinition", ANARCHY_STACK_ATTRIBUTE)
    if definition is None or foot is None or template is None or swap is None or stacks is None:
        return False
    template.Description = "Deathtrap Movement Speed: $NUMBER$"
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    targets = unrealsdk.find_enum("EEffectTarget")
    if (not rows or _path(rows[0].AttributeToModify) != "D_Attributes.Movement.AirSpeed"
            or rows[0].EffectTarget != targets.TARGET_Pets
            or len(rows) > 3
            or (len(rows) >= 2 and (rows[1].AttributeToModify != foot or rows[1].EffectTarget != targets.TARGET_Self))
            or (len(rows) == 3 and (rows[2].AttributeToModify != swap or rows[2].EffectTarget != targets.TARGET_Self))):
        raise ValueError("Unexpected Annoyed Android native effects")
    presentation = _find("AttributePresentationDefinition", ANNOYED_ANDROID + ":GR_GaigeMovementSpeed")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_GaigeMovementSpeed",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
        if presentation is None:
            return False
    presentation.Attribute = foot
    presentation.Description = "Gaige Movement Speed: $NUMBER$<br>Buff Duration: 6 seconds"
    row = copy.copy(rows[0] if len(rows) == 1 else rows[1])
    row.AttributeToModify, row.EffectTarget = foot, targets.TARGET_Self
    changed = len(rows) == 1
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row, field))
        changed |= (abs(float(value.BaseValueConstant)-.07) > 1e-6
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = .07, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    swap_presentation = _find("AttributePresentationDefinition", ANNOYED_ANDROID + ":GR_WeaponSwapSpeed")
    if swap_presentation is None:
        swap_presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_WeaponSwapSpeed",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if swap_presentation is None:
        return False
    swap_presentation.Attribute = swap
    swap_presentation.Description = "Weapon Swap Speed: +0.2% per rank per Anarchy stack"
    swap_presentation.bDontDisplayNumber = True
    swap_row = copy.copy(row if len(rows) < 3 else rows[2])
    swap_row.AttributeToModify, swap_row.EffectTarget = swap, targets.TARGET_Self
    swap_row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
    swap_row.GradeToStartApplyingEffect, swap_row.PerGradeUpgradeInterval, swap_row.BonusUpgradeList = 1, 1, []
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(swap_row, field))
        value.BaseValueConstant, value.BaseValueAttribute = 0., stacks
        # The native attribute measures swap time, so a faster swap uses a negative modifier.
        value.BaseValueScaleConstant, value.InitializationDefinition = -ANDROID_SWAP_PER_RANK, None
        setattr(swap_row, field, value)
    if len(rows) == 3:
        previous = rows[2]
        changed |= (previous.ModifierType != swap_row.ModifierType or previous.GradeToStartApplyingEffect != 1
                    or previous.PerGradeUpgradeInterval != 1 or bool(previous.BonusUpgradeList)
                    or any(not _same_duration(getattr(previous, field), getattr(swap_row, field))
                           for field in ("BaseModifierValue", "PerGradeUpgrade")))
    else:
        changed = True
    helper = _find("SkillDefinition", ANNOYED_ANDROID + ":GR_ReloadMovementBuff")
    if helper is None:
        helper = unrealsdk.construct_object("SkillDefinition", definition, "GR_ReloadMovementBuff",
            template_obj=definition, flags=int(ObjectFlags.KEEP_ALIVE))
    if helper is None:
        return False
    helper.SkillEffectDefinitions = [copy.copy(row)]
    helper.SkillEffectPresentations, helper.DamageEvents, helper.KillEvents, helper.TrackedActiveSkills = [], [], [], []
    helper.BehaviorProviderDefinition = helper.TrackedActiveSkill = helper.CustomStackCount = helper.ActionSkillArchetype = None
    helper.bSubjectToGradeRules, helper.MaxGrade, helper.InitialDuration = False, 1, 6.
    helper.DurationType = unrealsdk.find_enum("EEffectDurationType").DURATION_Timed
    helper.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Untracked
    if changed:
        definition.SkillEffectDefinitions = [rows[0], row, swap_row]
        _signatures.clear()
    definition.bAutoUpdateContexts, definition.SkillEffectUpdateIterval = True, .25
    presentations = list(definition.SkillEffectPresentations)
    missing = [stat for stat in (presentation, swap_presentation) if stat not in presentations]
    if missing:
        definition.SkillEffectPresentations = [*presentations, *missing]
    description = ("Increases your [skill]Movement Speed[-skill] and the [skill]Movement Speed[-skill] of [skill]Deathtrap[-skill]. "
        "Your Movement Speed bonus doubles while reloading and for a short time after completing a reload. "
        "Your [skill]Anarchy[-skill] stacks also increase your [skill]Weapon Swap Speed[-skill].")
    if definition.SkillDescription != description:
        definition.SkillDescription = description
    register_tuned_skill(ANNOYED_ANDROID)
    _android_helper_ref, _android_definition_id = WeakPointer(helper), int(definition._get_address())
    _android_reconcile = True
    _android_pending = False
    return True


def _activate_android_buff(controller: Any, manager: Any, helper: Any, rank: int, state: Any, now: float) -> None:
    global _android_state
    state.update(queued=False,pending=True,pending_until=now+2.)
    if manager.ActivateSkill(controller,helper,None,rank) is False:
        if _android_state is state:
            _android_state = None
        raise RuntimeError("Annoyed Android movement buff activation rejected")
    # No actor/skill reads after activation callbacks; maintenance binds the result.



def _grant_android_buff(controller: Any, identity: Any) -> None:
    global _android_state
    context = _context(controller)
    main = _android_source_ref() if _android_source_ref is not None else None
    helper = _android_helper_ref() if _android_helper_ref is not None else None
    if context is None or context[2] != identity or helper is None:
        return
    rank = _damage_rank(main,controller,_android_definition_id)
    now = float(context[0].TimeSeconds)
    if rank <= 0 or not math.isfinite(now) or context[1].IsInjuredDead():
        return
    state = _android_state
    if state is not None and state['identity'] == identity and now < state['expires']:
        state['expires'] = now+6.
        live = state['skill']()
        if (live is not None and live.Definition == helper and live.SkillInstigator == controller
                and live.SkillState == unrealsdk.find_enum("ESkillState").SKILL_Active):
            if float(live.StartTime) != now:
                live.StartTime = now
            if int(live.Grade) != rank:
                live.UpdateGrade(rank)
            return
        if state.get('queued') or (state.get('pending') and now < state['pending_until']):
            return
    manager = controller.GetSkillManager()
    if manager is None:
        return
    if not getattr(manager,'bUpdatingSkills',False):
        live = next((skill for skill in manager.ActiveSkills if skill.Definition == helper and skill.SkillInstigator == controller
                     and skill.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Deactivated),None)
        if live is not None:
            _android_state = dict(identity=identity,expires=now+6.,skill=WeakPointer(live),queued=False,pending=False)
            live.StartTime = now
            if int(live.Grade) != rank:
                live.UpdateGrade(rank)
            return
    state = dict(identity=identity,expires=now+6.,skill=lambda:None,queued=True,pending=False,pending_until=0.)
    _android_state = state
    if not getattr(manager,'bUpdatingSkills',False):
        _activate_android_buff(controller,manager,helper,rank,state,now)



def _sync_android_buff(controller: Any, manager: Any, skills: Any, identity: Any) -> bool:
    global _android_state, _android_reconcile
    helper = _android_helper_ref() if _android_helper_ref is not None else None
    if helper is None:
        return False
    state = _android_state
    if state is None and not _android_reconcile:
        return False
    existing = state['skill']() if state is not None else None
    if (existing is None or existing.Definition != helper or existing.SkillInstigator != controller
            or existing.SkillState == unrealsdk.find_enum("ESkillState").SKILL_Deactivated):
        existing = next((skill for skill in skills if skill.Definition == helper and skill.SkillInstigator == controller
                         and skill.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Deactivated),None)
    _android_reconcile = False
    rank, now = _effective_ranks.get(ANNOYED_ANDROID,0), float(controller.WorldInfo.TimeSeconds)
    if state is not None and state.get('reloading') and state['identity'] == identity:
        weapon = state['weapon']()
        pawn = controller.Pawn
        if (weapon is not None and not weapon.bDeleteMe and pawn.Weapon == weapon
                and weapon.Instigator == pawn and weapon.WorldInfo == controller.WorldInfo
                and int(weapon.GetReplicatedReloadState()) == int(unrealsdk.find_enum("EWeaponReloadState").RELOADSTATE_Reloading)):
            state['expires'] = now + 6.
        else:
            state['expires'], state['reloading'] = now, False
    if state is None or state['identity'] != identity or rank <= 0 or now >= state['expires'] or controller.Pawn.IsInjuredDead():
        _android_state = None
        if existing is not None:
            manager.DeactivateSkill(controller,helper)
            return True
        return False
    if existing is None:
        if state.get('queued'):
            _activate_android_buff(controller,manager,helper,rank,state,now)
            return True
        if not state.get('pending') or now >= state['pending_until']:
            _android_state = None
        return False
    state['skill'], state['pending'], state['queued'] = WeakPointer(existing), False, False
    start = state['expires']-6.
    if not math.isclose(float(existing.StartTime),start,abs_tol=1e-6):
        existing.StartTime = start
    if int(existing.Grade) != rank:
        existing.UpdateGrade(rank)
        return True
    return False



def _android_error(exc: Exception) -> None:
    key = "Annoyed Android reload buff: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _android_reload_context(weapon: Any) -> Any:
    if _android_source_ref is None or weapon is None or weapon.bDeleteMe:
        return None
    pawn = weapon.Instigator
    if pawn is None or pawn.bDeleteMe:
        return None
    controller = pawn.Controller
    if controller is None or _damage_rank(_android_source_ref(),controller,_android_definition_id) <= 0:
        return None
    context = _context(controller)
    if (context is None or pawn != context[1] or pawn.Weapon != weapon
            or weapon.WorldInfo != context[0] or pawn.IsInjuredDead()):
        return None
    return controller, context


@hook("WillowGame.WillowWeapon:BeginReload", Type.POST)
@hook("WillowGame.WillowWeapon:StartReload", Type.POST)
def begin_android_reload(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    try:
        resolved = _android_reload_context(weapon)
        if resolved is None:
            return
        if int(weapon.GetReplicatedReloadState()) != int(unrealsdk.find_enum("EWeaponReloadState").RELOADSTATE_Reloading):
            return  # A rejected reload must not activate the extra speed.
        controller, context = resolved
        _grant_android_buff(controller,context[2])
        state = _android_state
        if state is not None and state['identity'] == context[2]:
            state.update(reloading=True,weapon=WeakPointer(weapon))
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _android_error(exc)


@hook("WillowGame.WillowWeapon:ReloadDone", Type.PRE)
def begin_android_completion(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    _android_reload_frames.append(None)
    try:
        resolved = _android_reload_context(weapon)
        if resolved is None or not weapon.bAmmoRefilledDuringReload or int(weapon.ReloadCnt) <= int(weapon.AmmoLeftInClipDuringReload):
            return
        controller, context = resolved
        address = int(weapon._get_address())
        if any(frame is not None and frame[0] == address for frame in _android_reload_frames[:-1]):
            return
        _android_reload_frames[-1] = (address,WeakPointer(controller),context[2])
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _android_error(exc)


@hook("WillowGame.WillowWeapon:ReloadDone", Type.POST_UNCONDITIONAL)
def finish_android_completion(weapon: Any, _args: Any, _ret: Any, _func: Any) -> None:
    frame = _android_reload_frames.pop() if _android_reload_frames else None
    if frame is None:
        return
    try:
        resolved = _android_reload_context(weapon)
        if resolved is None:
            return
        controller, context = resolved
        if controller != frame[1]() or context[2] != frame[2] or int(weapon._get_address()) != frame[0]:
            return
        _grant_android_buff(controller,context[2])
        state = _android_state
        if state is not None and state['identity'] == context[2]:
            state['reloading'] = False
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _android_error(exc)


def _cleanup_android_buff(controller: Any) -> None:
    global _android_state
    _android_state = None
    helper = _android_helper_ref() if _android_helper_ref is not None else None
    if helper is not None and controller is not None and not controller.bDeleteMe:
        reference = WeakPointer(controller)
        _hide_burn_hud(controller, android=True)
        controller = reference()
        if controller is None or controller.bDeleteMe:
            return
        manager = controller.GetSkillManager()
        if manager is not None:
            manager.DeactivateSkill(controller,helper)


def _configure_cherry() -> bool:
    global _cherry_pending, _cherry_address
    definition = _find("SkillDefinition", ELECTRIC_CHERRY)
    nova = _find("Behavior_CauseDamage", CHERRY_NOVA)
    reload = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponReloadSpeed")
    stat = _find("AttributePresentationDefinition", ELECTRIC_CHERRY + ":AttributePresentationDefinition_1")
    if definition is None or nova is None or reload is None or stat is None:
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if not rows or any(_path(row.AttributeToModify) not in (
            "D_Attributes.Weapon.WeaponDamage", "D_Attributes.Weapon.WeaponReloadSpeed") for row in rows):
        raise ValueError("Unexpected Electric Cherry effects")
    row = copy.copy(rows[0])
    row.AttributeToModify, row.EffectTarget = reload, unrealsdk.find_enum("EEffectTarget").TARGET_Self
    for field,amount in (("BaseModifierValue",-.20),("PerGradeUpgrade",0.)):
        value = copy.copy(getattr(row,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row,field,value)
    if (len(rows) != 1 or rows[0].AttributeToModify != reload or rows[0].EffectTarget != row.EffectTarget
            or any(abs(float(getattr(rows[0],field).BaseValueConstant)-amount)>1e-6
                   or getattr(rows[0],field).BaseValueAttribute is not None
                   or getattr(rows[0],field).InitializationDefinition is not None
                   for field,amount in (("BaseModifierValue",-.20),("PerGradeUpgrade",0.)))):
        definition.SkillEffectDefinitions = [row]
        _signatures.clear()
    radius = nova.RadiusFormula
    if (float(radius.BaseValueConstant) != CHERRY_RADIUS or float(radius.BaseValueScaleConstant) != 1.
            or radius.BaseValueAttribute is not None or radius.InitializationDefinition is not None):
        radius = copy.copy(radius)
        radius.BaseValueConstant, radius.BaseValueScaleConstant = CHERRY_RADIUS, 1.
        radius.BaseValueAttribute = radius.InitializationDefinition = None
        nova.RadiusFormula = radius
    definition.SkillName = "Electric Cherry"
    definition.SkillDescription = ("Reloading your gun causes an [skill]Electrical Explosion[-skill], damaging nearby enemies. "
        "Reloading an [skill]empty magazine[-skill] causes a stronger explosion. "
        "Passively increases [skill]Reload Speed[-skill].")
    stat.Attribute, stat.Description = reload, "Reload Speed: $NUMBER$<br>Empty-Magazine Nova Damage: x3"
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_OppositeSign
    register_tuned_skill(ELECTRIC_CHERRY)
    _cherry_address = int(nova._get_address())
    _cherry_pending = False
    return True


def _set_cherry_scope(scope: Any, active: bool) -> None:
    behavior = scope['behavior']()
    if behavior is None or scope['active'] == active:
        return
    expected = scope['base'] if active else scope['scaled']
    if active and any(not _same_duration(getattr(behavior,field),value) for field,value in expected.items()):
        return
    scope['active'] = active
    desired = scope['scaled'] if active else scope['base']
    try:
        for field,value in desired.items():
            wanted = copy.copy(value)
            if not active:
                current = copy.copy(getattr(behavior,field))
                if not math.isclose(float(current.BaseValueScaleConstant),
                                    float(expected[field].BaseValueScaleConstant), rel_tol=1e-6, abs_tol=1e-7):
                    continue
                # Undo only our scale; keep external changes to constants/initializers.
                current.BaseValueScaleConstant = wanted.BaseValueScaleConstant
                wanted = current
            setattr(behavior,field,wanted)
            if not _same_duration(getattr(behavior,field),wanted):
                raise RuntimeError("Electric Cherry nova formula did not persist")
    except (AttributeError,TypeError,ValueError,RuntimeError):
        for field,value in scope['base'].items():
            setattr(behavior,field,copy.copy(value))
        scope['active'] = False
        raise


def _cleanup_cherry_scopes() -> None:
    for index in range(len(_cherry_frames)-1,-1,-1):
        frame = _cherry_frames[index]
        if frame is not None and frame['scope'] is not None:
            try:
                _set_cherry_scope(frame['scope'],False)
            except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
                _cherry_error(exc)
        _cherry_frames[index] = None


@hook("WillowGame.Behavior_CauseDamage:ApplyBehaviorToContext", Type.PRE)
def begin_cherry_nova(behavior: Any, args: Any, _ret: Any, _func: Any) -> Any:
    _cherry_frames.append(None)
    if behavior is None:
        return
    address = int(behavior._get_address())
    outburst = _outburst_node_matches(behavior, _outburst_damage_address, 'damage', actual=address)
    if not address or (not outburst and address != _cherry_address):
        return
    frame: dict[str,Any] = dict(scope=None,parent=None)
    _cherry_frames[-1] = frame
    try:
        for previous in reversed(_cherry_frames[:-1]):
            scope = previous['scope'] if previous is not None else None
            if scope is not None and scope['active']:
                frame['parent'] = scope
                _set_cherry_scope(scope,False)
                break
        if outburst:
            proc = _outburst_proc(args, 'ready')
            if proc is None:
                return Block
            packet, owner, source = proc
            if args.ContextObject not in (source, owner, owner.Pawn):
                return Block
            if not packet['token']['paid']:
                return Block
            if _damage_rank(source, owner, _outburst_definition_id) <= 0:
                return Block
            packet['phase'] = 'damage_running'
            frame['proc'] = packet
            return None
        if _cherry_source_ref is None:
            return
        controller = get_pc(possibly_loading=True)
        context = _context(controller,local_verified=True)
        if context is None:
            return
        world, pawn, _ = context
        source = _cherry_source_ref()
        if source is None or source.SkillInstigator != controller or source.Definition is None:
            return
        event_source = args.SelfObject
        if (args.ContextObject not in (controller,pawn)
                and (event_source is None or getattr(event_source,'SkillInstigator',None) != controller
                     or getattr(event_source,'Definition',None) != source.Definition)):
            return
        weapon = pawn.Weapon
        if (source.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Active or int(source.Grade)<=0
                or pawn.IsInjuredDead() or weapon is None or weapon.bDeleteMe
                or weapon.Instigator != pawn or weapon.WorldInfo != world):
            return
        factor = CHERRY_DAMAGE_MULTIPLIER * (3. if int(weapon.AmmoLeftInClipDuringReload) == 0 else 1.)
        base, scaled = {}, {}
        for field in ("DamageFormula","StatusEffectDamage"):
            value = copy.copy(getattr(behavior,field))
            scale = float(value.BaseValueScaleConstant)
            if not math.isfinite(scale):
                return
            base[field] = value
            value = copy.copy(value);value.BaseValueScaleConstant = scale*factor
            if not math.isfinite(float(value.BaseValueScaleConstant)):
                return
            scaled[field] = value
        scope = dict(behavior=WeakPointer(behavior),base=base,scaled=scaled,active=False)
        frame['scope'] = scope
        _set_cherry_scope(scope,True)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        if outburst:
            _outburst_scheduler_error(exc)
            return Block
        _cherry_error(exc)
        return None


@hook("WillowGame.Behavior_CauseDamage:ApplyBehaviorToContext", Type.POST)
def confirm_outburst_damage(_behavior: Any, _args: Any, _ret: Any, _func: Any) -> None:
    frame = _cherry_frames[-1] if _cherry_frames else None
    packet = frame.get('proc') if frame is not None else None
    if (packet is not None and _outburst_runtime is not None
            and _outburst_runtime['proc'] is packet and packet['phase'] == 'damage_running'):
        packet['phase'] = 'damaged'


@hook("WillowGame.Behavior_CauseDamage:ApplyBehaviorToContext", Type.POST_UNCONDITIONAL)
def finish_cherry_nova(_behavior: Any, _args: Any, _ret: Any, _func: Any) -> None:
    if not _cherry_frames:
        return
    frame = _cherry_frames.pop()
    if frame is None:
        return
    packet = frame.get('proc')
    if (packet is not None and packet['phase'] == 'damage_running' and _outburst_runtime is not None
            and _outburst_runtime['proc'] is packet):
        _outburst_runtime['proc'] = None
    try:
        if frame['scope'] is not None:
            _set_cherry_scope(frame['scope'],False)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _cherry_error(exc)
    finally:
        try:
            if frame['parent'] is not None:
                _set_cherry_scope(frame['parent'],True)
        except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
            _cherry_error(exc)


def _cherry_error(exc: Exception) -> None:
    key = "Electric Cherry: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_electrical_burn() -> bool:
    global _burn_pending, _burn_definition_id, _burn_helper_ref
    definition = _find("SkillDefinition", ELECTRICAL_BURN)
    template = _find("AttributePresentationDefinition", ELECTRICAL_BURN + ":AttributePresentationDefinition_0")
    if definition is None or template is None or not definition.SkillEffectDefinitions:
        return False
    gun_damage = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponDamage")
    if gun_damage is None:
        return False
    def private(kind: str, name: str, original: Any = None) -> Any:
        existing = _find(kind, ELECTRICAL_BURN+":"+name)
        if existing is not None:
            return existing
        return unrealsdk.construct_object(kind,definition,name,template_obj=original,flags=int(ObjectFlags.KEEP_ALIVE))
    display = private("AttributeDefinition", "GR_GunStackDisplay")
    context = private("NoContextNeededAttributeContextResolver", "GR_GunStackContext")
    zero = private("ConstantAttributeValueResolver", "GR_GunStackZero")
    stat = private("AttributePresentationDefinition", "GR_GunStack", template)
    # Clear the retired helper as well, so reconfiguration cannot retain old effects.
    helper = private("SkillDefinition", "GR_FireRateBuff", definition)
    if any(item is None for item in (display,context,zero,stat,helper)):
        return False
    zero.ConstantValue = 0.
    display.ContextResolverChain, display.ValueResolverChain = [context],[zero]
    display.AttributeDataType = unrealsdk.find_enum("EAttributeDataType").ADT_Float
    row = copy.copy(definition.SkillEffectDefinitions[0])
    row.AttributeToModify, row.EffectTarget = display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    row.ModifierType = unrealsdk.find_enum("EModifierType").MT_PostAdd
    row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1,1,[]
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row,field))
        value.BaseValueConstant, value.BaseValueScaleConstant = BURN_GUN_DAMAGE_PER_RANK,1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row,field,value)
    definition.SkillEffectDefinitions = [row]
    stat.Attribute = display
    stat.Description = (f"Gun Damage per Stack: $NUMBER$<br>Maximum Stacks: {BURN_STACK_CAP}"
                        f"<br>Buff Duration: {BURN_BUFF_DURATION:g} seconds")
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    stat.bDisplayAsPercentage, stat.bDisplayAsInverse, stat.bDontDisplayPlusSign = True,False,False
    stat.bDisplayPercentAsFloat, stat.FloatPrecision = False,0
    definition.SkillEffectPresentations = [stat]
    for item in (definition,helper):
        item.DamageEvents, item.KillEvents, item.TrackedActiveSkills = [],[],[]
        item.BehaviorProviderDefinition = item.TrackedActiveSkill = None
        item.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Untracked
    buff = copy.copy(row)
    buff.AttributeToModify, buff.EffectTarget = gun_damage, unrealsdk.find_enum("EEffectTarget").TARGET_Self
    buff.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
    helper.SkillEffectDefinitions, helper.SkillEffectPresentations = [buff],[]
    helper.DurationType = unrealsdk.find_enum("EEffectDurationType").DURATION_Timed
    helper.InitialDuration = BURN_BUFF_DURATION
    helper.bSubjectToGradeRules, helper.MaxGrade = False,1
    helper.CustomStackCount = helper.ActionSkillArchetype = None
    definition.SkillDescription = ("Applying a [skill]Status Effect[-skill] to an enemy grants a stack of "
        "[skill]Gun Damage[-skill]. Applying another status effect refreshes the duration of all stacks.")
    register_tuned_skill(ELECTRICAL_BURN)
    register_tuned_skill(ELECTRICAL_BURN+":GR_FireRateBuff")
    _burn_definition_id, _burn_helper_ref = int(definition._get_address()),WeakPointer(helper)
    _burn_pending = False
    _signatures.clear()
    key = "Electrical Burn configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info(
            f"[GaigeRebalance] Electrical Burn: +{BURN_GUN_DAMAGE_PER_RANK:.0%} Gun Damage per rank per confirmed status application; "
            f"max {BURN_STACK_CAP} stacks, shared {BURN_BUFF_DURATION:g}-second duration")
    return True


def _begin_burn_status(component: Any, args: Any) -> None:
    if not _burn_status_frames:
        _burn_status_ledger.clear()
    _burn_status_frames.append(None)
    if _burn_source_ref is None or component is None or args is None:
        return
    try:
        definition = args.StatusEffectDefinition
        if definition is None:
            return
        source = _burn_source_ref() if _burn_source_ref is not None else None
        owner = source.SkillInstigator if source is not None else None
        if _damage_rank(source, owner, _burn_definition_id) <= 0:
            return
        local = _context(owner)
        if local is None or local[1].IsInjuredDead():
            return
        world,pawn,identity = local
        author = args.InstigatedBy
        if author is None and getattr(args,'bIsFromSpreading',False):
            author = getattr(args.SpreadSource,'EventInstigator',None)
        if author is None and getattr(args,'DamageCauser',None) is not None:
            resolve = getattr(args.DamageCauser,'GetControllerResponsibleForDamage',None)
            if callable(resolve):
                author = resolve()
        target = component.OwnerTarget
        if (author not in (owner,pawn) or definition is None or target is None or target == pawn
                or target.bDeleteMe or target.WorldInfo != world
                or not callable(getattr(target,'GetOpinion',None))
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum('EOpinion').OPINION_Enemy)):
            return
        key = (identity,int(component._get_address()),int(definition._get_address()))
        ledger = _burn_status_ledger.get(key)
        if ledger is None:
            ledger = dict(before=_outburst_status_snapshot(component,definition,owner,pawn),credited={})
            _burn_status_ledger[key] = ledger
        _burn_status_frames[-1] = dict(owner=WeakPointer(owner),component=WeakPointer(component),
            definition=WeakPointer(definition),identity=identity,ledger=ledger)
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _burn_error(exc)


def _finish_burn_status() -> None:
    global _burn_state, _burn_next_status_check
    frame = _burn_status_frames.pop() if _burn_status_frames else None
    try:
        if frame is None:
            return
        owner,component,definition = frame['owner'](),frame['component'](),frame['definition']()
        local = _context(owner)
        source = _burn_source_ref() if _burn_source_ref is not None else None
        if (local is None or local[2] != frame['identity'] or component is None or definition is None
                or local[1].IsInjuredDead()):
            return
        target = component.OwnerTarget
        if target is None or target.bDeleteMe or target.WorldInfo != local[0]:
            return
        after = _outburst_status_snapshot(component,definition,owner,local[1])
        ledger = frame['ledger']; confirmed = 0
        for key,count in after.items():
            delta = max(0,count-ledger['before'].get(key,0))
            confirmed += max(0,delta-ledger['credited'].get(key,0))
            ledger['credited'][key] = max(delta,ledger['credited'].get(key,0))
        if confirmed <= 0:
            return
        now = float(local[0].TimeSeconds)
        if not math.isfinite(now):
            return
        if _damage_rank(source,owner,_burn_definition_id) <= 0:
            return
        state = _burn_state
        stacks = 0
        if state is not None and state['identity'] == local[2] and state['stamp'] <= now < state['expires']:
            stacks = state['stacks']
        _burn_state = dict(identity=local[2], stacks=min(BURN_STACK_CAP, stacks + confirmed),
            stamp=now, expires=now + BURN_BUFF_DURATION, hud_duration=BURN_BUFF_DURATION)
        _burn_next_status_check = 0.
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _burn_error(exc)
    finally:
        if not _burn_status_frames:
            _burn_status_ledger.clear()


def _process_mind_shock(controller: Any) -> None:
    """Dispatch confirmed extra statuses outside the original native status callback."""
    if not _mind_shock_queue or _mind_shock_queue[0]['owner']() != controller:
        return
    batch = _mind_shock_queue[:8]
    del _mind_shock_queue[:8]
    applied: set[tuple[int, float]] = set()
    proxy = shock = None
    for event in batch:
        try:
            local = _context(controller)
            if (local is None or local[2] != event['identity'] or local[1].IsInjuredDead()
                    or _effective_ranks.get(SHOCK_STORM, 0) <= 0):
                return
            world, pawn, _ = local
            target = event['target']()
            base, damage_source = event['base'], event['damage_source']()
            if (damage_source is None or float(world.TimeSeconds) >= event['until'] or target is None or target.bDeleteMe
                    or target.WorldInfo != world):
                continue
            key = (int(target._get_address()), base)
            if key in applied or float(target.GetHealth()) <= 0.:
                continue
            component = target.GetStatusEffectsComponent()
            if (component is None or component.OwnerTarget != target or not component.bCanApplyStatusEffects
                    or float(component.ShockChanceResistanceModifier) <= 0.
                    or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum('EOpinion').OPINION_Enemy)):
                continue
            if proxy is None:
                shock = _find("StatusEffectDefinition", "GD_Shock.StatusEffect.Status_Shock")
                definition = _find("SkillDefinition", SHOCK_STORM)
                if shock is None or definition is None:
                    return
                proxy = _find("Behavior_AttemptStatusEffect", SHOCK_STORM + ":GR_Electrocute")
                if proxy is None:
                    proxy = unrealsdk.construct_object("Behavior_AttemptStatusEffect", definition,
                        "GR_Electrocute", flags=int(ObjectFlags.KEEP_ALIVE))
                if proxy is None:
                    return
            original = copy.copy(proxy.StatusEffectDamage)
            formula = copy.copy(original)
            formula.BaseValueConstant, formula.BaseValueScaleConstant = base, 1.
            formula.BaseValueAttribute = formula.InitializationDefinition = None
            try:
                if getattr(proxy, "StatusEffect", None) != shock:
                    proxy.StatusEffect = shock
                proxy.StatusEffectDamage = formula
                # DamageType takes the original damage-source class; the separate
                # status definition supplies the Shock element.
                component.ApplyStatusEffect(InstigatedBy=controller, DamageType=damage_source,
                    StatusEffectDefinition=shock, DamageCauser=proxy, HitRegion=None)
                applied.add(key)
            finally:
                proxy.StatusEffectDamage = original
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            _mind_error(exc)


def _process_burn_damage(controller: Any) -> None:
    """Apply queued stack changes only on the safe tick; idle frames do no skill scans."""
    global _burn_next_status_check
    state = _burn_state
    if state is None or controller is None:
        return
    try:
        if int(controller._get_address()) != state['identity'][0]:
            return
        world = controller.WorldInfo
        if world is None or world.bDeleteMe or world.Pauser:
            return
        now = float(world.TimeSeconds)
        if state['stamp'] <= now < _burn_next_status_check:
            return
        local = _context(controller)
        if local is None or local[2] != state['identity'] or now < state['stamp']:
            _cleanup_burn_buff(controller)
            return
        _burn_next_status_check = state['expires']
        manager = controller.GetSkillManager()
        if manager is not None and not manager.bUpdatingSkills:
            _sync_burn_buff(controller,manager,list(manager.ActiveSkills),local[2])
        else:
            _burn_next_status_check = 0.  # Retry after native skill updates have completed.
    except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
        _burn_error(exc)


def _sync_burn_buff(controller: Any, manager: Any, skills: Any, identity: Any) -> bool:
    global _burn_state
    helper = _burn_helper_ref() if _burn_helper_ref is not None else None
    if helper is None:
        return False
    active = unrealsdk.find_enum('ESkillState').SKILL_Active
    existing = next((skill for skill in skills if skill.Definition == helper
        and skill.SkillInstigator == controller and skill.SkillState == active),None)
    state = _burn_state
    source = _burn_source_ref() if _burn_source_ref is not None else None
    rank = _damage_rank(source,controller,_burn_definition_id)
    now = float(controller.WorldInfo.TimeSeconds)
    if (state is None or state['identity'] != identity or rank <= 0 or controller.Pawn.IsInjuredDead()
            or now < state['stamp'] or now >= state['expires']):
        _burn_state = None
        if existing is not None:
            manager.DeactivateSkill(controller,helper)
            return True
        had_visual = _burn_hud_active
        _hide_burn_hud(controller)
        return had_visual
    grade = rank * state['stacks']
    if existing is None:
        helper.InitialDuration = max(.001,state['expires']-now)
        if manager.ActivateSkill(controller,helper,None,grade) is False:
            raise RuntimeError('Electrical Burn stack buff activation rejected')
        return True  # Activation invalidates the caller's skill snapshot.
    duration = max(.001,state['expires']-now)
    if float(existing.Duration) != duration or float(existing.StartTime) != now:
        # Only change timing when the absolute expiry changes, not on every reconciliation.
        if not math.isclose(float(existing.StartTime)+float(existing.Duration),state['expires'],abs_tol=1e-6):
            existing.StartTime,existing.Duration = now,duration
    if int(existing.Grade) != grade:
        existing.UpdateGrade(grade)
        return True
    return False


def _cleanup_burn_buff(controller: Any) -> None:
    global _burn_state, _burn_next_status_check
    _burn_state, _burn_next_status_check = None,0.
    if controller is not None and not controller.bDeleteMe:
        helper = _burn_helper_ref() if _burn_helper_ref is not None else None
        manager = controller.GetSkillManager()
        if helper is not None and manager is not None:
            manager.DeactivateSkill(controller,helper)
        _hide_burn_hud(controller)


def _hide_burn_hud(controller: Any, *, sterner: bool = False, sparkle: bool = False, mind: bool = False, cooldown: bool = False, android: bool = False, buck: bool = False) -> None:
    global _burn_hud_active, _sterner_hud_active, _sparkle_hud_active, _mind_hud_active, _clap_hud_active, _android_hud_active, _buck_hud_active
    if not (_buck_hud_active if buck else _android_hud_active if android else _clap_hud_active if cooldown else _mind_hud_active if mind else _sparkle_hud_active if sparkle else _sterner_hud_active if sterner else _burn_hud_active):
        return
    if buck:
        _buck_hud_active = False
    elif android:
        _android_hud_active = False
    elif cooldown:
        _clap_hud_active = False
    elif mind:
        _mind_hud_active = False
    elif sparkle:
        _sparkle_hud_active = False
    elif sterner:
        _sterner_hud_active = False
    else:
        _burn_hud_active = False
    path = BUCK_UP + ":GR_BuckCooldownHUD" if buck else ANNOYED_ANDROID + ":GR_ReloadMovementHUD" if android else EXPLOSIVE_CLAP + ":GR_RescueCooldownHUD" if cooldown else SHOCK_STORM + ":GR_MindHUD" if mind else MAKE_IT_SPARKLE + ":GR_ElectrocuteHUD" if sparkle else (MADE_OF_STERNER_STUFF + ":GR_ResistanceHUD") if sterner else (ELECTRICAL_BURN + ":GR_FireRateHUD")
    feedback = _find("SkillDefinition", path)
    manager = controller.GetSkillManager()
    if feedback is not None and manager is not None:
        movie = controller.GetHUDMovie()
        movie_ref = WeakPointer(movie) if movie is not None else None
        manager.DeactivateSkill(controller, feedback)
        movie = movie_ref() if movie_ref is not None else None
        if movie is not None:
            movie.UpdateSkillIcons()
        return  # No reads from the native skill snapshot after callbacks.


def _burn_hud_slot(controller: Any, movie: Any, feedback: Any, skills: Any) -> int | None:
    occupied: set[int] = set()
    visited: set[int] = set()
    tracked = {2, 3, 5, 6}
    def reserve(definition: Any) -> None:
        if definition is None or definition == feedback:
            return
        address = int(definition._get_address())
        if address in visited:
            return
        if len(visited) >= 512:
            raise RuntimeError("Electrical Burn HUD tracked-skill graph limit")
        visited.add(address)
        if int(definition.TrackedSkillType) in tracked:
            occupied.add(int(definition.TrackedSkillHUDSlot))
        reserve(definition.TrackedActiveSkill)
        for child in definition.TrackedActiveSkills:
            reserve(child)
    for entry in movie.AvailableTrackedSkills:
        if entry.SkillDef is not None and entry.SkillDef != feedback:
            reserve(entry.SkillDef)
            if int(entry.SkillDef.TrackedSkillType) in tracked and int(entry.RemappedSlot) >= 0:
                occupied.add(int(entry.RemappedSlot))
    for item in controller.PlayerSkillTree.Skills:
        if int(item.Grade) > 0:
            reserve(item.Definition)
    for skill in skills:
        reserve(skill.Definition)
    own_active = any(skill.Definition == feedback and skill.SkillInstigator == controller for skill in skills)
    own_slot = int(movie.GetRemappedSlot(feedback))
    for index, state in enumerate(movie.CachedTSkillIcon_TrigResp):
        if state.Icon is not None and not (own_active and index == own_slot and state.Icon == feedback.SkillIcon):
            occupied.add(index)
    capacity = min(11, len(movie.CachedTSkillIcon_TrigResp))
    preferred = int(feedback.TrackedSkillHUDSlot)
    if 0 <= preferred < capacity and preferred not in occupied:
        return preferred
    return next((slot for slot in range(capacity) if slot not in occupied), None)


def _prepare_sterner_counter(feedback: Any) -> bool:
    path = _path(feedback)
    if path is None:
        return False
    count = _find("AttributeDefinition", path + ".StackCount")
    if count is None:
        count = unrealsdk.construct_object("AttributeDefinition", feedback, "StackCount", flags=int(ObjectFlags.KEEP_ALIVE))
    if count is None:
        return False
    context = _find("SkillAttributeContextResolver", path + ".StackCount.SkillContext")
    if context is None:
        context = unrealsdk.construct_object("SkillAttributeContextResolver", count, "SkillContext", flags=int(ObjectFlags.KEEP_ALIVE))
    resolver = _find("ObjectPropertyAttributeValueResolver", path + ".StackCount.GradeValue")
    if resolver is None:
        resolver = unrealsdk.construct_object("ObjectPropertyAttributeValueResolver", count, "GradeValue", flags=int(ObjectFlags.KEEP_ALIVE))
    if context is None or resolver is None:
        return False
    context.AssociatedSkill = feedback
    resolver.PropertyName, resolver.CachedProperty = "Grade", None
    count.bIsSimpleAttribute = True
    count.AttributeDataType = unrealsdk.find_enum("EAttributeDataType").ADT_Int
    count.ContextResolverChain, count.ValueResolverChain = [context], [resolver]
    if (list(count.ContextResolverChain) != [context] or list(count.ValueResolverChain) != [resolver]
            or context.AssociatedSkill != feedback or str(resolver.PropertyName) != "Grade"):
        raise RuntimeError("Made of Sterner Stuff HUD counter was not retained")
    feedback.CustomStackCount = count
    return True


def _sync_burn_hud(controller: Any, *, sterner: bool = False, sparkle: bool = False, mind: bool = False, cooldown: bool = False, android: bool = False, buck: bool = False) -> None:
    """Show a visual-only native skill in a free HUD slot."""
    global _burn_hud_active, _sterner_hud_active, _sparkle_hud_active, _mind_hud_active, _clap_hud_active, _android_hud_active, _buck_hud_active
    timed_cooldown = cooldown or buck
    cooldowns = _buck_cooldowns if buck else _clap_cooldowns
    state: dict[str, Any] | None = _android_state if android else None if timed_cooldown else _mind_state if mind else _sparkle_buff if sparkle else _sterner_state if sterner else _burn_state
    path = BUCK_UP if buck else ANNOYED_ANDROID if android else EXPLOSIVE_CLAP if cooldown else SHOCK_STORM if mind else MAKE_IT_SPARKLE if sparkle else MADE_OF_STERNER_STUFF if sterner else ELECTRICAL_BURN
    duration = BUCK_COOLDOWN if buck else 6. if android else HELPING_HAND_COOLDOWN if cooldown else 10. if mind else STERNER_DURATION if sterner else float(state.get("hud_duration", 1.)) if state is not None else 1.
    burn_stacks = not (sterner or sparkle or mind or timed_cooldown or android)
    stack_cap = 3 if mind else 5 if sterner else BURN_STACK_CAP if burn_stacks else 1
    count = min(stack_cap, max(1, int(state['stacks']))) if stack_cap > 1 and state is not None else 1
    def set_active(value: bool) -> None:
        global _burn_hud_active, _sterner_hud_active, _sparkle_hud_active, _mind_hud_active, _clap_hud_active, _android_hud_active, _buck_hud_active
        if buck:
            _buck_hud_active = value
        elif android:
            _android_hud_active = value
        elif cooldown:
            _clap_hud_active = value
        elif mind:
            _mind_hud_active = value
        elif sparkle:
            _sparkle_hud_active = value
        elif sterner:
            _sterner_hud_active = value
        else:
            _burn_hud_active = value
    if state is None and not (timed_cooldown and cooldowns) and not (_buck_hud_active if buck else _android_hud_active if android else _clap_hud_active if cooldown else _mind_hud_active if mind else _sparkle_hud_active if sparkle else _sterner_hud_active if sterner else _burn_hud_active):
        return
    try:
        context = _context(controller)
        if context is None:
            return
        world, pawn, identity = context
        if timed_cooldown:
            entry = cooldowns.get(identity[0])
            remaining = max(0., entry[1] - time.monotonic()) if entry is not None and entry[0]() == controller else 0.
            if remaining > 0.:
                state = dict(identity=identity, expires=float(world.TimeSeconds)+remaining)
            elif entry is not None and entry[0]() == controller:
                cooldowns.pop(identity[0], None)
        if (state is None or state['identity'] != identity
                or (not sparkle and float(world.TimeSeconds) >= state['expires'])
                or (not (sparkle or mind or timed_cooldown) and pawn.IsInjuredDead()) or _effective_ranks.get(path, 0) <= 0):
            _hide_burn_hud(controller, sterner=sterner, sparkle=sparkle, mind=mind, cooldown=cooldown, android=android, buck=buck)
            return
        witness_only = sparkle or burn_stacks
        live = None if timed_cooldown or witness_only else state['skill']()
        if not (timed_cooldown or witness_only) and (live is None or live.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Active):
            _hide_burn_hud(controller, sterner=sterner, sparkle=sparkle, mind=mind, cooldown=cooldown, android=android, buck=buck)
            return
        get_movie = getattr(controller, "GetHUDMovie", None)
        movie: Any = cast(Any, get_movie()) if callable(get_movie) else None
        tree = getattr(controller, "PlayerSkillTree", None)
        manager = controller.GetSkillManager()
        if movie is None or tree is None or not tree.bInitialized or manager is None or manager.bUpdatingSkills:
            return
        name = "GR_BuckCooldownHUD" if buck else "GR_ReloadMovementHUD" if android else "GR_RescueCooldownHUD" if cooldown else "GR_MindHUD" if mind else "GR_ElectrocuteHUD" if sparkle else "GR_ResistanceHUD" if sterner else "GR_FireRateHUD"
        feedback = _find("SkillDefinition", path + ":" + name)
        if feedback is None:
            reference = _android_source_ref if android else _mind_source_ref if mind else _sparkle_source_ref if sparkle else _sterner_source_ref if sterner else _burn_source_ref
            source = reference() if reference is not None else None
            cooldown_ref = _buck_definition_ref if buck else _clap_definition_ref
            main = (cooldown_ref() if cooldown_ref is not None else None) if timed_cooldown else source.Definition if source is not None else None
            if main is None:
                return
            feedback = unrealsdk.construct_object("SkillDefinition", main, name,
                template_obj=main, flags=int(ObjectFlags.KEEP_ALIVE))
            if feedback is None:
                return
            feedback.SkillEffectDefinitions, feedback.SkillEffectPresentations = [], []
            feedback.BehaviorProviderDefinition = feedback.TrackedActiveSkill = feedback.CustomStackCount = None
            feedback.DamageEvents, feedback.KillEvents, feedback.TrackedActiveSkills = [], [], []
            feedback.ActionSkillArchetype = None
            feedback.TrackedSkillType = unrealsdk.find_enum("ETrackedSkillType").TRACKEDSKILL_Triggered
            durations = unrealsdk.find_enum("EEffectDurationType")
            feedback.DurationType = durations.DURATION_Infinite if sparkle else durations.DURATION_Timed
            feedback.InitialDuration, feedback.MaxGrade, feedback.bSubjectToGradeRules = (
                0. if sparkle else duration, stack_cap, False)
            feedback.SkillName = "Buck Up Cooldown" if buck else "Annoyed Android" if android else "Helping Hand Cooldown" if cooldown else "Mind Shock" if mind else "Make It Sparkle" if sparkle else "Made of Sterner Stuff" if sterner else "Electrical Burn"
            # Gameplay helper inherits the original skill icon and foot constraints.
        if (sterner or mind or burn_stacks) and feedback.CustomStackCount is None:
            if not _prepare_sterner_counter(feedback):
                return
        skills = list(manager.ActiveSkills)
        visual = next((skill for skill in skills if skill.Definition == feedback
                       and skill.SkillInstigator == controller
                       and skill.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Deactivated), None)
        slot = _burn_hud_slot(controller, movie, feedback, skills)
        if slot is None or (visual is not None and
                (int(feedback.TrackedSkillHUDSlot) != slot or int(movie.GetRemappedSlot(feedback)) != slot)):
            if visual is not None:
                set_active(True)
                _hide_burn_hud(controller, sterner=sterner, sparkle=sparkle, mind=mind, cooldown=cooldown, android=android, buck=buck)
            return  # Retry allocation next maintenance; bonuses remain active.
        if int(feedback.TrackedSkillHUDSlot) != slot:
            feedback.TrackedSkillHUDSlot = slot
        if not any(entry.SkillDef == feedback for entry in movie.AvailableTrackedSkills):
            movie.AddTrackedSkill(feedback)
            return  # Registration can remap native entries; re-evaluate next time.
        if int(movie.GetRemappedSlot(feedback)) != slot:
            entries = [copy.copy(entry) for entry in movie.AvailableTrackedSkills]
            for entry in entries:
                if entry.SkillDef == feedback:
                    entry.RemappedSlot = slot
            movie.AvailableTrackedSkills = entries
            if int(movie.GetRemappedSlot(feedback)) != slot:
                return
        if int(movie.NumPurchasedTrigRespSlots) < slot + 1:
            movie.NumPurchasedTrigRespSlots = slot + 1
        if visual is None:
            if sparkle:
                now_real = time.monotonic()
                if now_real < state.get('hud_pending_until', 0.):
                    return
                state['hud_pending_until'] = now_real + 2.
            else:
                remaining = max(0., state['expires'] - float(world.TimeSeconds))
                if remaining <= 0.:
                    return
                feedback.InitialDuration = remaining
            set_active(True)
            if manager.ActivateSkill(controller, feedback, None, count) is False:
                set_active(False)
                if sparkle:
                    state.pop('hud_pending_until', None)
                    raise RuntimeError("Make It Sparkle HUD activation rejected")
                raise RuntimeError("Electrical Burn HUD activation rejected")
            return
        set_active(True)
        if sparkle:
            state.pop('hud_pending_until', None)
        else:
            start = state['expires'] - duration
            if float(visual.Duration) != duration:
                visual.Duration = duration
            if not math.isclose(float(visual.StartTime), start, abs_tol=1e-6):
                visual.StartTime = start
        if int(visual.Grade) != count:
            visual.UpdateGrade(count)
            return
        if movie.CachedTSkillIcon_TrigResp[slot].Icon != feedback.SkillIcon:
            movie.UpdateSkillIcons()
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        (_buck_error if buck else _android_error if android else _clap_error if cooldown else _mind_error if mind else _sparkle_error if sparkle else _sterner_error if sterner else _burn_error)(exc)


def _burn_error(exc: Exception) -> None:
    key = "Electrical Burn buff: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _configure_discord_bonuses() -> bool:
    global _discord_bonuses_pending
    main = _find("SkillDefinition", DISCORD)
    active = _find("SkillDefinition", DISCORD + "_Active")
    fire = _find("ConstantAttributeValueResolver", "GD_Tulip_Mechromancer_Skills.Misc.Att_Discord_FireRate:ConstantAttributeValueResolver_1")
    accuracy = _find("AttributeDefinition", "GD_Tulip_Mechromancer_Skills.Misc.Att_Discord_Accuracy")
    critical = _find("AttributeDefinition", DISCORD_CRITICAL_ATTRIBUTE)
    template = _find("AttributePresentationDefinition", DISCORD + ":AttributePresentationDefinition_0")
    if main is None or active is None or fire is None or accuracy is None or critical is None or template is None:
        return False
    if len(accuracy.ValueResolverChain) != 1:
        raise ValueError("Unexpected Discord accuracy resolver chain")
    accuracy_value = accuracy.ValueResolverChain[0]
    if not hasattr(accuracy_value, "ConstantValue"):
        raise ValueError("Discord accuracy constant resolver unavailable")
    health_path = "D_Attributes.HealthResourcePool.HealthPassiveRegenerationRate"
    definitions = []
    for definition in (main, active):
        original_rows = list(definition.SkillEffectDefinitions)
        rows = [copy.copy(row) for row in original_rows if _path(row.AttributeToModify) != WEAPON_SWAP_ATTRIBUTE]
        heals = [row for row in rows if _path(row.AttributeToModify) == health_path]
        crits = [i for i,row in enumerate(rows) if row.AttributeToModify == critical]
        if len(heals) != 1 or len(crits) > 1:
            raise ValueError("Unexpected Discord bonus effects")
        definitions.append((definition, rows, heals[0], crits, len(rows) != len(original_rows)))
    critical_presentation = _find("AttributePresentationDefinition", DISCORD + ":GR_CriticalDamage")
    if critical_presentation is None:
        critical_presentation = unrealsdk.construct_object("AttributePresentationDefinition", main, "GR_CriticalDamage",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if critical_presentation is None:
        return False
    critical_presentation.Attribute = critical
    critical_presentation.Description = "Critical Hit Damage: $NUMBER$"
    critical_presentation.bDontDisplayNumber = False
    critical_presentation.bDisplayAsPercentage, critical_presentation.bDisplayAsInverse = True,False
    critical_presentation.bDontDisplayPlusSign, critical_presentation.bUseCustomNumberPlacement = False,True
    critical_presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    critical_presentation.bValueRemappingEnabled = False
    any_changed = False
    for definition, rows, heal, crits, changed in definitions:
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(heal, field))
            attribute = value.BaseValueAttribute if definition is active and field == "BaseModifierValue" else None
            constant = .05 if definition is main and field == "BaseModifierValue" else 0.
            scale = .05 if attribute is not None else 1.
            changed |= (float(value.BaseValueConstant)!=constant or value.BaseValueAttribute!=attribute
                        or float(value.BaseValueScaleConstant)!=scale or value.InitializationDefinition is not None)
            value.BaseValueConstant, value.BaseValueAttribute = constant, attribute
            value.BaseValueScaleConstant, value.InitializationDefinition = scale, None
            setattr(heal,field,value)
        # The native main Spread preview uses the shared Bonuses resolver;
        # bind it to the same accuracy resolver as the active effect.
        for row in rows:
            if _path(row.AttributeToModify) == "D_Attributes.Weapon.WeaponSpread":
                for field in ("BaseModifierValue", "PerGradeUpgrade"):
                    value = copy.copy(getattr(row,field))
                    changed |= value.BaseValueAttribute != accuracy
                    value.BaseValueAttribute = accuracy
                    setattr(row,field,value)
        # Mirror the native regeneration indicator so the bonus is gated by
        # Discord's active state, never by Anarchy count or passive skill rank.
        crit_row = copy.copy(rows[crits[0]] if crits else heal)
        crit_row.AttributeToModify = critical
        crit_row.EffectTarget = (unrealsdk.find_enum("EEffectTarget").TARGET_Self if definition is active
                                else unrealsdk.find_enum("EEffectTarget").TARGET_None)
        crit_row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
        crit_row.GradeToStartApplyingEffect,crit_row.PerGradeUpgradeInterval,crit_row.BonusUpgradeList = 1,1,[]
        indicator = heal.BaseModifierValue.BaseValueAttribute if definition is active else None
        for field in ("BaseModifierValue","PerGradeUpgrade"):
            value = copy.copy(getattr(crit_row,field))
            value.BaseValueAttribute = indicator if field=="BaseModifierValue" else None
            value.InitializationDefinition = None
            value.BaseValueConstant = DISCORD_CRITICAL_BONUS if field=="BaseModifierValue" and indicator is None else 0.
            value.BaseValueScaleConstant = DISCORD_CRITICAL_BONUS if field=="BaseModifierValue" and indicator is not None else 1.
            setattr(crit_row,field,value)
        if crits:
            previous = rows[crits[0]]
            changed |= (previous.EffectTarget != crit_row.EffectTarget or previous.ModifierType != crit_row.ModifierType
                or previous.GradeToStartApplyingEffect != 1 or previous.PerGradeUpgradeInterval != 1 or bool(previous.BonusUpgradeList)
                or any(not _same_duration(getattr(previous,field),getattr(crit_row,field))
                       for field in ("BaseModifierValue","PerGradeUpgrade")))
            rows[crits[0]] = crit_row
        else:
            rows.append(crit_row)
            changed = True
        if changed:
            definition.SkillEffectDefinitions = rows
            any_changed = True
    if abs(float(fire.ConstantValue)+.50)>1e-6:
        fire.ConstantValue = -.50
        any_changed = True
    if abs(float(accuracy_value.ConstantValue)+1.15)>1e-6:
        accuracy_value.ConstantValue = -1.15
        any_changed = True
    if any_changed:
        _signatures.clear()
    presentations = list(main.SkillEffectPresentations)
    updated = [p for p in presentations
               if p.Attribute != critical and _path(p.Attribute) != WEAPON_SWAP_ATTRIBUTE] + [critical_presentation]
    if presentations != updated:
        main.SkillEffectPresentations = updated
    main.SkillDescription = ("Prematurely reloading activates [skill]Discord[-skill], increasing [skill]Accuracy[-skill], "
        "[skill]Fire Rate[-skill], [skill]Critical Hit Damage[-skill], and [skill]Health Regeneration[-skill]. "
        "You constantly lose [skill]Anarchy[-skill] stacks while [skill]Discord[-skill] is active. "
        "Discord can be deactivated by prematurely reloading again.")
    register_tuned_skill(DISCORD)
    register_tuned_skill(DISCORD + "_Active")
    _discord_bonuses_pending = False
    return True


def _configure_discord() -> bool:
    global _discord_pending
    branch = _find("SkillTreeBranchDefinition", ORDERED_CHAOS_BRANCH)
    discord = _find("SkillDefinition", DISCORD)
    claws = _find("SkillDefinition", WITH_CLAWS)
    provider = _find("BehaviorProviderDefinition", DISCORD_PROVIDER)
    delay = _find("Behavior_Delay", DISCORD_DECAY_DELAY)
    if branch is None or discord is None or claws is None or provider is None or delay is None:
        return False
    tiers = [copy.copy(tier) for tier in branch.Tiers]
    for tier in tiers:
        tier.Skills = list(tier.Skills)
    if len(tiers) != 6 or len(tiers[2].Skills) != 3 or len(tiers[5].Skills) != 1:
        raise ValueError("Unexpected Ordered Chaos tree layout")
    current = (_path(tiers[2].Skills[1]), _path(tiers[5].Skills[0]))
    expected = (WITH_CLAWS, DISCORD)
    if current not in ((DISCORD, WITH_CLAWS), expected):
        raise ValueError("Discord / With Claws cells were changed externally")
    matches = [(sequence, node) for sequence in provider.BehaviorSequences
               for node in sequence.BehaviorData2 if node.Behavior == delay]
    if len(matches) != 1:
        raise ValueError("Discord decay delay is not unique")
    sequence, node = matches[0]
    output = int(node.OutputLinks.ArrayIndexAndLength)
    index, count = output >> 16, output & 65535
    links = sequence.ConsolidatedOutputLinkData
    if count != 1 or index >= len(links):
        raise ValueError("Unexpected Discord decay output")
    destination = int(links[index].LinkIdAndLinkedBehavior) & 0xffffff
    if (destination >= len(sequence.BehaviorData2) or
            _path(sequence.BehaviorData2[destination].Behavior) != DISCORD_PROVIDER + ".Behavior_CompareFloat_499"):
        raise ValueError("Discord delay no longer leads to its native stack check")
    packed = int(node.LinkedVariables.ArrayIndexAndLength)
    start, length = packed >> 16, packed & 65535
    if length:
        variables = sequence.ConsolidatedVariableLinkData
        if length != 1 or start >= len(variables) or str(variables[start].PropertyName) != "Delay":
            raise ValueError("Unexpected Discord delay binding")
    # Modify only the scalar binding in place. Replacing the sequence array
    # would endanger its opaque native variable payload and unrelated events.
    previous = float(delay.Delay)
    delay.Delay = 2.2
    if packed:
        node.LinkedVariables.ArrayIndexAndLength = 0
    if (int(node.LinkedVariables.ArrayIndexAndLength) != 0
            or not math.isclose(float(delay.Delay), 2.2, rel_tol=1e-6, abs_tol=1e-6)):
        delay.Delay = previous
        node.LinkedVariables.ArrayIndexAndLength = packed
        raise RuntimeError("Discord decay interval did not persist")
    if current != expected:
        tiers[2].Skills[1], tiers[5].Skills[0] = claws, discord
        branch.Tiers = tiers
        if (_path(branch.Tiers[2].Skills[1]), _path(branch.Tiers[5].Skills[0])) != expected:
            raise RuntimeError("Discord / With Claws swap did not persist")
    _discord_pending = False
    key = "Discord configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Discord / With Claws positions swapped; Discord consumes one Anarchy stack every 2.2 seconds")
    return True


def _configure_enchantress() -> bool:
    global _ee_pending, _ee_definition_id, _ee_shock, _ee_skill_source, _ee_gun_sources
    definition = _find("SkillDefinition", EVIL_ENCHANTRESS)
    stat = _find("AttributePresentationDefinition", EVIL_ENCHANTRESS + ":AttributePresentationDefinition_0")
    shock = _find("WillowDamageTypeDefinition", "GD_Shock.DamageType.DmgType_Shock_Impact")
    guns = tuple(_find("Class", "WillowGame.WillowDmgSource_" + name) for name in ("Bullet", "Rocket"))
    skill_source = _find("Class", "WillowGame.WillowDmgSource_Skill")
    if definition is None or stat is None or shock is None or skill_source is None or any(item is None for item in guns):
        return False
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    if len(rows) != 1 or _path(rows[0].AttributeToModify) != "D_Attributes.DamageSourceModifiers.InstigatedStatusEffectDamageModifier":
        raise ValueError("Unexpected Evil Enchantress native effect")
    row = rows[0]
    none_target = unrealsdk.find_enum("EEffectTarget").TARGET_None
    changed = row.EffectTarget != none_target
    row.EffectTarget = none_target
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(row, field))
        changed |= (abs(float(value.BaseValueConstant) - EE_SHOCK_DAMAGE_PER_RANK) > 1e-6
                    or float(value.BaseValueScaleConstant) != 1.
                    or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
        value.BaseValueConstant, value.BaseValueScaleConstant = EE_SHOCK_DAMAGE_PER_RANK, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    definition.SkillDescription = ("[skill]Kill Skill[-skill]. Killing an enemy causes your guns to deal "
        "additional [skill]Shock Damage[-skill] for a short time.")
    stat.Description = "Bonus Shock Damage: $NUMBER$"
    stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    stat.bDontDisplayPlusSign = False
    register_tuned_skill(EVIL_ENCHANTRESS)
    _ee_definition_id = int(definition._get_address())
    _ee_shock, _ee_skill_source, _ee_gun_sources = shock, skill_source, guns
    _ee_pending = False
    key = "Evil Enchantress configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info(
            f"[GaigeRebalance] Evil Enchantress configured: native kill window, +{EE_SHOCK_DAMAGE_PER_RANK:.0%} extra shock damage per rank on gun hits")
    return True


def _ee_error(exc: Exception) -> None:
    key = "Evil Enchantress: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


@hook("WillowGame.WillowAIPawn:TakeDamage", Type.PRE)
def begin_enchantress_hit(target: Any, args: Any, _ret: Any, _func: Any) -> None:
    _begin_mind_hit(target,args)
    _begin_outburst_hit(target,args)
    _ee_hits.append(None)
    if _ee_source_ref is None or _ee_scopes or len(_ee_hits) > 32:
        return
    try:
        # Reject status/skill/melee events before consulting live skill metadata.
        source = args.DamageType
        if source is None or not any(source._inherits(base) for base in _ee_gun_sources):
            return
        controller = args.InstigatedBy
        rank = _damage_rank(_ee_source_ref(), controller, _ee_definition_id)
        if rank <= 0:
            return
        context = _context(controller)
        if context is None:
            return
        world, pawn, identity = context
        if (rank <= 0 or pawn.IsInjuredDead() or target is None or target.bDeleteMe
                or target.WorldInfo != world or target == pawn
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        _ee_hits[-1] = dict(target=int(target._get_address()), identity=identity, rank=rank, damage=None)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _ee_error(exc)


def _capture_enchantress_damage(pipeline: Any, args: Any, summary: Any) -> None:
    if not _ee_hits or _ee_scopes or summary is None:
        return
    frame = _ee_hits[-1]
    if frame is None or frame['damage'] is not None:
        return
    try:
        source = args.InDamageSource
        if source is None or not any(source._inherits(base) for base in _ee_gun_sources):
            return
        if (args.InDamagedActor is None or args.InDamageInstigator is None
                or int(args.InDamagedActor._get_address()) != frame['target']
                or int(args.InDamageInstigator._get_address()) != frame['identity'][0]):
            return
        damage_type = pipeline.GetDamageTypeDef()
        if damage_type is None or damage_type.IsHealingDamageType():
            return
        health, shield = float(summary.FinalDamage), float(summary.DamageDealtToShields)
        if health >= 0. and shield >= 0. and math.isfinite(health + shield) and health + shield > 0.:
            frame['damage'] = health + shield
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _ee_error(exc)


@hook("WillowGame.WillowAIPawn:TakeDamage", Type.POST_UNCONDITIONAL)
def finish_enchantress_hit(target: Any, args: Any, _ret: Any, _func: Any) -> None:
    if _outburst_hit_frames:
        _outburst_hit_frames.pop()
    _finish_mind_hit()
    if not _ee_hits:
        return
    frame = _ee_hits.pop()
    if frame is None or frame['damage'] is None or _ee_scopes or _ee_source_ref is None:
        return
    try:
        controller = args.InstigatedBy
        context = _context(controller)
        if context is None or context[2] != frame['identity']:
            return
        rank = _damage_rank(_ee_source_ref(), controller, _ee_definition_id)
        if (rank <= 0 or target is None or target.bDeleteMe or int(target._get_address()) != frame['target']
                or target.WorldInfo != context[0] or float(target.GetHealth()) <= 0.):
            return
        expected = frame['damage'] * EE_SHOCK_DAMAGE_PER_RANK * min(rank, frame['rank'])
        if not math.isfinite(expected) or expected <= 0.:
            return
        if len(_ee_pending_hits) >= 256:
            _ee_error(RuntimeError("Shock queue capacity reached; extra hit skipped"))
            return
        hit = args.HitLocation
        _ee_pending_hits.append(dict(owner=WeakPointer(controller), target=WeakPointer(target), frame=frame,
            location=(float(hit.X), float(hit.Y), float(hit.Z)), until=time.monotonic()+1.))
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _ee_error(exc)


def _process_enchantress_hits(controller: Any) -> None:
    if not _ee_pending_hits or controller is None:
        return
    if _ee_hits or _ee_scopes or _gorilla_frames or _pony_frames:
        return  # Never re-enter damage from a native hit's POST callback.
    started = time.monotonic()
    for _ in range(min(32, len(_ee_pending_hits))):
        entry = _ee_pending_hits[0]
        if entry['owner']() != controller:
            if entry['owner']() is None:
                _ee_pending_hits.popleft()
                continue
            return
        _ee_pending_hits.popleft()
        try:
            context = _context(controller)
            target, frame = entry['target'](), entry['frame']
            source = _ee_source_ref() if _ee_source_ref is not None else None
            rank = _damage_rank(source, controller, _ee_definition_id)
            if (context is None or context[2] != frame['identity'] or time.monotonic() > entry['until']
                    or rank <= 0 or target is None or target.bDeleteMe or target.WorldInfo != context[0]
                    or float(target.GetHealth()) <= 0.
                    or int(target.GetOpinion(context[1])) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
                continue
            expected = frame['damage'] * EE_SHOCK_DAMAGE_PER_RANK * min(rank, frame['rank'])
            if not math.isfinite(expected) or expected <= 0.:
                continue
            location = unrealsdk.make_struct("Vector", X=entry['location'][0],Y=entry['location'][1],Z=entry['location'][2])
            _dispatch_enchantress_shock(controller, target, context, frame, location, expected)
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            _ee_error(exc)
        if time.monotonic()-started >= .002:
            break  # Bound work per frame, without inspecting global actor lists.


def _enchantress_damage_recipient(controller: Any, target: Any, context: Any, expected: float) -> tuple[Any, float] | None:
    """Resolve native linked-body forwarding before entering another TakeDamage VM frame."""
    seen: set[int] = set()
    source_ref = _ee_source_ref
    for _ in range(8):
        if (target is None or target.bDeleteMe or target.WorldInfo != context[0]
                or not callable(getattr(target, 'GetHealth', None))
                or float(target.GetHealth()) <= 0.
                or not callable(getattr(target, 'GetOpinion', None))
                or int(target.GetOpinion(context[1])) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return None
        address = int(target._get_address())
        if address in seen:
            raise RuntimeError("Evil Enchantress linked damage parent cycle; extra hit cancelled")
        seen.add(address)
        body = getattr(target, 'BodyClass', None)
        if body is None or not body.bDamageParent:
            return target, expected
        parent = target.GetParent()
        current = _context(controller)
        if current is None or current[2] != context[2] or _ee_source_ref is not source_ref:
            return None
        if parent is None:
            return target, expected  # The native parent branch is inactive without a parent.
        target_ref, parent_ref = WeakPointer(target), WeakPointer(parent)
        expected = float(target.ModifyParentDamage(expected))
        current = _context(controller)
        target, parent = target_ref(), parent_ref()
        if (current is None or current[2] != context[2] or _ee_source_ref is not source_ref
                or target is None or target.bDeleteMe or parent is None or parent.bDeleteMe
                or target.GetParent() != parent
                or not math.isfinite(expected) or expected <= 0.):
            return None
        target = parent
    raise RuntimeError("Evil Enchantress linked damage parent depth exceeded; extra hit cancelled")


def _dispatch_enchantress_shock(controller: Any, target: Any, context: Any, frame: Any, location: Any, expected: float) -> None:
    recipient = _enchantress_damage_recipient(controller, target, context, expected)
    if recipient is None:
        return
    resolved, expected = recipient
    if resolved != target:
        location = unrealsdk.make_struct("Vector", X=0., Y=0., Z=0.)
        key = "Evil Enchantress linked parent resolved"
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.info("[GaigeRebalance] Evil Enchantress: extra Shock routed directly to native damage parent")
    target = resolved
    if _path(getattr(target, 'AIClass', None)) == EE_MOTOR_MAMA_BIKE:
        # Leave the scripted destruction to the original attack. Do not change HP,
        # the death graph, or other enemies' lethal extra-Shock damage.
        health, shield = float(target.GetHealth()), float(target.GetShieldStrength())
        if not math.isfinite(health + shield):
            return
        safe_damage = max(0., shield) + max(0., health - 1.)
        if expected > safe_damage:
            expected = safe_damage
            key = "Evil Enchantress Motor Mama death guard"
            if key not in _reported:
                _reported.add(key)
                unrealsdk.logging.info("[GaigeRebalance] Evil Enchantress: Motor Mama bike extra Shock is nonlethal; native attacks retain scripted destruction")
        if expected <= 0.:
            return
    emitter = context[1]
    emitter_ref, world_id = WeakPointer(emitter), frame['identity'][1]
    pipeline = emitter.GetDamagePipeline(InDamageTypeDef=_ee_shock, InImpactDef=None,
        inCanHitFriendly=False, InHitObject=target)
    if pipeline is None:
        raise RuntimeError("Could not borrow shock damage pipeline")
    scope = dict(pipeline=int(pipeline._get_address()), target=int(target._get_address()), owner=frame['identity'][0],
                 expected=expected, claimed=False, cancelled=False)
    _ee_scopes.append(scope)
    try:
        target.TakeDamage(Damage=expected, InstigatedBy=controller, HitLocation=location,
            Momentum=unrealsdk.make_struct("Vector", X=0., Y=0., Z=0.), DamageType=_ee_skill_source,
            HitInfo=unrealsdk.make_struct("TraceHitInfo"), DamageCauser=None, Pipeline=pipeline)
        if not scope['claimed'] and not scope['cancelled']:
            _ee_error(RuntimeError("Shock event did not reach its dedicated pipeline; hit will not be replayed"))
    finally:
        _ee_scopes.pop()
        live = emitter_ref()
        if (not scope['cancelled'] and live is not None and not live.bDeleteMe and live.WorldInfo is not None
                and not live.WorldInfo.bDeleteMe and int(live.WorldInfo._get_address()) == world_id):
            live.ReleaseDamagePipeline(Pipeline=pipeline)


@hook("WillowGame.WillowDamagePipeline:AdjustDamage", Type.PRE)
def normalize_enchantress_shock(pipeline: Any, args: Any, _ret: Any, func: Any) -> Any:
    if _pony_transfers:
        transfer = _pony_transfers[-1]
        owner = int(args.InDamageInstigator._get_address()) if args.InDamageInstigator is not None else 0
        if (not transfer['claimed'] and not transfer['cancelled'] and int(pipeline._get_address()) == transfer['pipeline']
                and args.InDamagedActor is not None and int(args.InDamagedActor._get_address()) == transfer['target']
                and owner == transfer['owner'] and pipeline.GetDamageTypeDef() == transfer['type']):
            return _normalize_expected_hit(pipeline, args, func, transfer, _pony_error)
    if not _ee_scopes:
        return None
    scope = _ee_scopes[-1]
    if (scope['claimed'] or scope['cancelled'] or int(pipeline._get_address()) != scope['pipeline']
            or args.InDamagedActor is None or args.InDamageInstigator is None
            or int(args.InDamagedActor._get_address()) != scope['target']
            or int(args.InDamageInstigator._get_address()) != scope['owner']
            or pipeline.GetDamageTypeDef() != _ee_shock):
        return None
    return _normalize_expected_hit(pipeline, args, func, scope, _ee_error)


def _normalize_expected_hit(pipeline: Any, args: Any, func: Any, scope: dict[str, Any], report: Any) -> Any:
    target = args.InDamagedActor
    before = max(0., float(target.GetShieldStrength()))
    scope['claimed'] = True
    with unrealsdk.hooks.prevent_hooking_direct_calls():
        native = func(args)
    # The native body has already executed: every subsequent path must Block.
    after, changed = None, False
    try:
        if scope['cancelled'] or target.bDeleteMe:
            return Block, native
        health, shield = float(native.FinalDamage), float(native.DamageDealtToShields)
        if not math.isfinite(health + shield) or health + shield <= 0.:
            return Block, native  # Preserve blocked/immune hits.
        summary = copy.copy(native)
        summary.DamageDealtToShields = (0. if scope.get('preserve_bypass') and shield <= 0.
            else min(scope['expected'], before))
        summary.FinalDamage = scope['expected'] - summary.DamageDealtToShields
        summary.bWasCrit = False
        summary.bWasOneShotKill = float(summary.PreviousHealth) > 0. and summary.FinalDamage >= float(summary.PreviousHealth)
        after = max(0., float(target.GetShieldStrength()))
        pipeline.DamageSummary = summary
        if after < before - .0001:
            changed = True
            target.SetShieldStrength(before - summary.DamageDealtToShields)
        scope['dealt'] = summary.FinalDamage + summary.DamageDealtToShields
        return Block, summary
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        try:
            if not scope['cancelled'] and not target.bDeleteMe:
                if changed and after is not None:
                    target.SetShieldStrength(after)
                pipeline.DamageSummary = native
        except (AttributeError, TypeError, ValueError, RuntimeError) as cleanup:
            report(cleanup)
        report(exc)
        return Block, native


def _configure_sparkle() -> bool:
    global _sparkle_pending, _sparkle_definition_id, _sparkle_shock_type, _sparkle_elemental_types
    definition = _find("SkillDefinition", MAKE_IT_SPARKLE)
    template = _find("AttributePresentationDefinition", MAKE_IT_SPARKLE + ":AttributePresentationDefinition_0")
    elemental_display = _find("AttributeDefinition", SPARKLE_ELEMENTAL_ATTRIBUTES[0])
    if definition is None or template is None or elemental_display is None:
        return False
    attributes = _received_damage_attributes(definition)
    if attributes is None:
        return False
    _gorilla_attributes.update(attributes)
    rows = [copy.copy(row) for row in definition.SkillEffectDefinitions
            if not (_path(row.AttributeToModify) or "").startswith(MAKE_IT_SPARKLE + ":GR_Vulnerability")]
    if not rows:
        raise ValueError("Make It Sparkle native presentation missing")
    presentation = _find("AttributePresentationDefinition", MAKE_IT_SPARKLE + ":GR_ElementalDamage")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElementalDamage",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if presentation is None:
        return False
    row = copy.copy(rows[0])
    row.AttributeToModify, row.EffectTarget = elemental_display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    row.ModifierType = unrealsdk.find_enum("EModifierType").MT_Scale
    row.GradeToStartApplyingEffect, row.PerGradeUpgradeInterval, row.BonusUpgradeList = 1, 1, []
    for field, amount in (("BaseModifierValue", SPARKLE_ELEMENTAL_AMP), ("PerGradeUpgrade", 0.)):
        value = copy.copy(getattr(row, field))
        value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
        value.BaseValueAttribute = value.InitializationDefinition = None
        setattr(row, field, value)
    preview_attribute = attributes["ReceivedBulletDamageModifier"]
    rows = [r for r in rows if _path(r.AttributeToModify) not in (
        "D_Attributes.Weapon.WeaponDamage", *SPARKLE_ELEMENTAL_ATTRIBUTES)
        and r.AttributeToModify != preview_attribute]
    preview = copy.copy(row)
    preview.AttributeToModify = preview_attribute
    preview.EffectTarget = unrealsdk.find_enum("EEffectTarget").TARGET_None
    value = copy.copy(preview.BaseModifierValue)
    value.BaseValueConstant = SPARKLE_DAMAGE
    preview.BaseModifierValue = value
    definition.SkillEffectDefinitions = [*rows, row, preview]
    vulnerability = _find("AttributePresentationDefinition", MAKE_IT_SPARKLE + ":GR_ElectrocuteDamage")
    if vulnerability is None:
        vulnerability = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_ElectrocuteDamage",
            template_obj=template, flags=int(ObjectFlags.KEEP_ALIVE))
    if vulnerability is None:
        return False
    vulnerability.Attribute, vulnerability.Description = preview_attribute, "Damage to Electrocuted Enemies: $NUMBER$"
    vulnerability.bDisplayAsPercentage, vulnerability.bDisplayAsInverse = True, False
    vulnerability.bDontDisplayPlusSign, vulnerability.bDontDisplayNumber = False, False
    vulnerability.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    presentation.Attribute, presentation.Description = elemental_display, "Elemental Amp Damage: $NUMBER$"
    presentation.bDisplayAsPercentage, presentation.bDisplayAsInverse = True, False
    presentation.bDontDisplayPlusSign = False
    presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    presentations = [p for p in definition.SkillEffectPresentations
                     if not (_path(p) or "").startswith(MAKE_IT_SPARKLE + ":GR_Vulnerability")
                     and not (_path(p) or "").endswith((":GR_ShockGunDamage", ":GR_SlagDamage"))]
    if presentation not in presentations:
        presentations.append(presentation)
    if vulnerability not in presentations:
        presentations.append(vulnerability)
    definition.SkillEffectPresentations = presentations
    definition.SkillDescription = ("Shooting [skill]Deathtrap[-skill] with an elemental weapon "
        "[skill]charges him with that element[-skill], causing his melee attacks to deal additional damage of that element. "
        "Passively increases your [skill]Elemental Amp Damage[-skill], including Slag. Enemies suffering from [skill]Electrocute[-skill] "
        "take increased damage from you and Deathtrap.")
    register_tuned_skill(MAKE_IT_SPARKLE)
    _sparkle_definition_id = int(definition._get_address())
    _sparkle_shock_type = int(unrealsdk.find_enum("EStatusEffectType").STATUS_EFFECT_Shock)
    elements = unrealsdk.find_enum("EDamageType")
    _sparkle_elemental_types = frozenset(int(kind) for kind in (
        elements.DAMAGE_TYPE_Incindiary, elements.DAMAGE_TYPE_Shock, elements.DAMAGE_TYPE_Corrosive,
        elements.DAMAGE_TYPE_Explosive, elements.DAMAGE_TYPE_Amp))
    _sparkle_pending = False
    key = "Make It Sparkle configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Make It Sparkle: original infusion retained; +20% passive Elemental Amp Damage including Slag; electrocuted enemies take 25% more damage from Gaige and Deathtrap")
    return True


def _sparkle_target_bonus(owner: Any, target: Any, world: Any, damage_type: Any = None) -> float:
    source = _sparkle_source_ref() if _sparkle_source_ref is not None else None
    if _damage_rank(source,owner,_sparkle_definition_id) <= 0:
        return 0.
    amp = (SPARKLE_ELEMENTAL_AMP if damage_type is not None and _sparkle_elemental_types
        and int(damage_type.DamageType) in _sparkle_elemental_types else 0.)
    now = float(world.TimeSeconds)
    if not math.isfinite(now):
        return 0.
    key = (int(world._get_address()),int(target._get_address()))
    cached = _sparkle_hit_cache.get(key)
    if cached is not None and cached[0] == now and cached[1]() == target:
        return (1. + amp) * (1. + (SPARKLE_DAMAGE if cached[2] else 0.)) - 1.
    get_component = getattr(target,"GetStatusEffectsComponent",None)
    component: Any = get_component() if callable(get_component) else None
    if component is None:
        tracked = _sparkle_targets.get(key)
        component = tracked['component']() if tracked is not None and tracked['target']() == target else None
    active = False
    if component is not None and component.OwnerTarget == target:
        for effect in component.ActiveStatusEffects:
            definition = effect.StatusEffectDefinition
            if definition is None or int(definition.StatusEffectType) != _sparkle_shock_type:
                continue
            if definition.bIsInfiniteDuration or float(effect.Duration) > float(effect.TotalElapsedTime):
                active = True
                break
    if key not in _sparkle_hit_cache and len(_sparkle_hit_cache) >= 128:
        _sparkle_hit_cache.pop(next(iter(_sparkle_hit_cache)))
    _sparkle_hit_cache[key] = (now, WeakPointer(target), active)
    identity = _owner
    if active and component is not None and identity is not None and identity[1] == key[0] and key not in _sparkle_targets:
        _track_sparkle_target(key, identity, target, component)
    return (1. + amp) * (1. + (SPARKLE_DAMAGE if active else 0.)) - 1.


def _sparkle_error(exc: Exception) -> None:
    key = "Make It Sparkle: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _cleanup_sparkle_buff() -> None:
    global _sparkle_buff
    state, _sparkle_buff = _sparkle_buff, None
    if state is None:
        return
    try:
        owner = state['owner']()
        if owner is not None and not owner.bDeleteMe:
            _hide_burn_hud(owner, sparkle=True)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _sparkle_error(exc)


def _track_sparkle_target(key: tuple[int, int], identity: tuple[int, int, int], target: Any, component: Any) -> None:
    global _sparkle_next_sync
    entry = _sparkle_targets.get(key)
    if entry is not None and entry['identity'] == identity and entry['target']() == target and entry['component']() == component:
        return
    if entry is None and len(_sparkle_targets) >= 128:
        _sparkle_targets.pop(next(iter(_sparkle_targets)))
    _sparkle_targets[key] = dict(identity=identity, target=WeakPointer(target), component=WeakPointer(component))
    if _sparkle_buff is None:
        _sparkle_next_sync = 0.  # The next player tick can show even a short Electrocute.


def _observe_sparkle_status(component: Any, args: Any) -> None:
    if _sparkle_source_ref is None or component is None or args is None:
        return
    try:
        definition = args.StatusEffectDefinition
        if definition is None or int(definition.StatusEffectType) != _sparkle_shock_type:
            return
        source = _sparkle_source_ref()
        owner = source.SkillInstigator if source is not None else None
        local = _context(owner)
        if local is None or _damage_rank(source, owner, _sparkle_definition_id) <= 0:
            return
        world, pawn, identity = local
        target = component.OwnerTarget
        if (target is None or target.bDeleteMe or target == pawn or target.WorldInfo != world
                or float(target.GetHealth()) <= 0.
                or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
            return
        key = (identity[1], int(target._get_address()))
        _sparkle_hit_cache.pop(key, None)
        _track_sparkle_target(key, identity, target, component)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _sparkle_error(exc)


def _sync_sparkle_buff(controller: Any) -> None:
    global _sparkle_buff, _sparkle_next_sync
    if not _sparkle_targets and _sparkle_buff is None:
        return
    now_real = time.monotonic()
    if now_real < _sparkle_next_sync:
        return
    source = _sparkle_source_ref() if _sparkle_source_ref is not None else None
    owner = source.SkillInstigator if source is not None else (_sparkle_buff['owner']() if _sparkle_buff is not None else None)
    if controller is None or owner is None or controller != owner:
        return
    try:
        local = _context(owner)
        if local is None:
            return
        _sparkle_next_sync = now_real + .25
        world, pawn, identity = local
        if _damage_rank(source, owner, _sparkle_definition_id) <= 0:
            _sparkle_targets.clear()
        deadline = float(world.TimeSeconds)
        for key, entry in tuple(_sparkle_targets.items()):
            target, component = entry['target'](), entry['component']()
            if (entry['identity'] != identity or target is None or target.bDeleteMe or component is None
                    or target.WorldInfo != world or component.OwnerTarget != target or float(target.GetHealth()) <= 0.
                    or int(target.GetOpinion(pawn)) != int(unrealsdk.find_enum("EOpinion").OPINION_Enemy)):
                _sparkle_targets.pop(key, None)
                continue
            remaining = 0.
            for effect in component.ActiveStatusEffects:
                definition = effect.StatusEffectDefinition
                if definition is None or int(definition.StatusEffectType) != _sparkle_shock_type:
                    continue
                value = (3600. if definition.bIsInfiniteDuration else float(effect.Duration) - float(effect.TotalElapsedTime))
                if math.isfinite(value) and value > remaining:
                    remaining = value
            if remaining <= 0.:
                _sparkle_targets.pop(key, None)
            else:
                deadline = float(world.TimeSeconds) + remaining
                break  # One live witness is enough; defer other status-list reads.
        remaining = deadline - float(world.TimeSeconds)
        if remaining <= 0.:
            _cleanup_sparkle_buff()
            return
        state = _sparkle_buff
        if state is None or state['identity'] != identity:
            state = dict(identity=identity, owner=WeakPointer(owner), expires=deadline, hud_attempts=2)
            _sparkle_buff = state
        else:
            state['expires'] = deadline

        _sparkle_next_sync = now_real + min(.25, remaining)
        if not _sparkle_hud_active and state['hud_attempts'] > 0:
            # Registration and activation may take separate ticks. Try both promptly,
            # then let the existing one-second HUD maintenance handle slot contention.
            state['hud_attempts'] -= 1
            if state['hud_attempts'] > 0:
                _sparkle_next_sync = now_real
            _sync_burn_hud(owner, sparkle=True)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _sparkle_error(exc)
        _cleanup_sparkle_buff()


def _configure_pony() -> bool:
    global _pony_pending, _pony_definition_id, _pony_skill_source
    definition = _find("SkillDefinition", POTENT_PONY)
    stat = _find("AttributePresentationDefinition", POTENT_PONY + ":AttributePresentationDefinition_0")
    if stat is None:
        stat = _find("AttributePresentationDefinition", POTENT_PONY + ":GR_DamageTransfer")
    skill_source = _find("Class", "WillowGame.WillowDmgSource_Skill")
    damage = _find("AttributeDefinition", "D_Attributes.Weapon.WeaponDamage")
    if definition is None or stat is None or skill_source is None or damage is None:
        return False
    original_rows = [copy.copy(row) for row in definition.SkillEffectDefinitions]
    self_target = unrealsdk.find_enum("EEffectTarget").TARGET_Self
    rows = [row for row in original_rows if not (row.EffectTarget == self_target and
            _path(row.AttributeToModify) == "D_Attributes.HealthResourcePool.HealthMaxValue_Player")]
    pets = unrealsdk.find_enum("EEffectTarget").TARGET_Pets
    candidates = [row for row in rows if row.EffectTarget == pets and
                  _path(row.AttributeToModify) == "D_Attributes.HealthResourcePool.HealthMaxValue"]
    if len(candidates) != 1:
        raise ValueError("Unexpected Potent as a Pony Deathtrap health effect")
    display_path = POTENT_PONY + ":GR_TransferDisplay"
    display = _find("AttributeDefinition", display_path)
    if display is None:
        display = unrealsdk.construct_object("AttributeDefinition", definition, "GR_TransferDisplay",
            flags=int(ObjectFlags.KEEP_ALIVE))
    if display is None:
        return False
    resolver = _find("ConstantAttributeValueResolver", display_path + ".GR_ZeroValue")
    if resolver is None:
        resolver = unrealsdk.construct_object("ConstantAttributeValueResolver", display, "GR_ZeroValue",
            flags=int(ObjectFlags.KEEP_ALIVE))
    context = _find("NoContextNeededAttributeContextResolver", display_path + ".GR_DisplayContext")
    if context is None:
        context = unrealsdk.construct_object("NoContextNeededAttributeContextResolver", display, "GR_DisplayContext",
            flags=int(ObjectFlags.KEEP_ALIVE))
    presentation = _find("AttributePresentationDefinition", POTENT_PONY + ":GR_DamageTransfer")
    if presentation is None:
        presentation = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_DamageTransfer",
            template_obj=stat, flags=int(ObjectFlags.KEEP_ALIVE))
    if resolver is None or context is None or presentation is None:
        return False
    resolver.ConstantValue = 0.
    display.bIsSimpleAttribute = False
    display.AttributeDataType = unrealsdk.find_enum("EAttributeDataType").ADT_Float
    display.ContextResolverChain, display.ValueResolverChain = [context], [resolver]
    presentation.Attribute, presentation.Description = display, "Damage transferred to Deathtrap: $NUMBER$"
    presentation.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    preview = copy.copy(candidates[0])
    preview.AttributeToModify, preview.EffectTarget = display, unrealsdk.find_enum("EEffectTarget").TARGET_None
    changed = len(rows) != len(original_rows)
    for row, amount in ((candidates[0], .10), (preview, .05)):
        for field in ("BaseModifierValue", "PerGradeUpgrade"):
            value = copy.copy(getattr(row, field))
            if row is candidates[0]:
                changed |= (abs(float(value.BaseValueConstant)-amount) > 1e-6
                            or float(value.BaseValueScaleConstant) != 1.
                            or value.BaseValueAttribute is not None or value.InitializationDefinition is not None)
            value.BaseValueConstant, value.BaseValueScaleConstant = amount, 1.
            value.BaseValueAttribute = value.InitializationDefinition = None
            setattr(row, field, value)
    matches = [i for i,row in enumerate(rows) if row.AttributeToModify == display]
    if len(matches) > 1:
        raise ValueError("Duplicate Potent as a Pony preview")
    if matches:
        old = rows[matches[0]]
        changed |= old.EffectTarget != preview.EffectTarget
        changed |= any(abs(float(getattr(old,field).BaseValueConstant)-.05)>1e-6
                       or float(getattr(old,field).BaseValueScaleConstant) != 1.
                       or getattr(old,field).BaseValueAttribute is not None
                       or getattr(old,field).InitializationDefinition is not None
                       for field in ("BaseModifierValue","PerGradeUpgrade"))
        rows[matches[0]] = preview
    else:
        rows.append(preview)
        changed = True
    damage_stat = _find("AttributePresentationDefinition", POTENT_PONY + ":GR_DeathtrapDamage")
    if damage_stat is None:
        damage_stat = unrealsdk.construct_object("AttributePresentationDefinition", definition, "GR_DeathtrapDamage",
            template_obj=presentation, flags=int(ObjectFlags.KEEP_ALIVE))
    if damage_stat is None:
        return False
    damage_stat.Attribute, damage_stat.Description = damage, "Deathtrap Damage: $NUMBER$"
    damage_stat.bDisplayAsPercentage, damage_stat.bDontDisplayPlusSign = True, False
    damage_stat.bDisplayAsInverse, damage_stat.bDontDisplayNumber = False, False
    damage_stat.SignStyle = unrealsdk.find_enum("EAttributeValueSignStyle").SIGNSTYLE_Positive
    damage_preview = copy.copy(preview)
    damage_preview.AttributeToModify = damage
    for field in ("BaseModifierValue", "PerGradeUpgrade"):
        value = copy.copy(getattr(damage_preview, field))
        value.BaseValueConstant = PONY_DAMAGE_PER_RANK
        setattr(damage_preview, field, value)
    damage_matches = [i for i, row in enumerate(rows) if row.AttributeToModify == damage]
    if len(damage_matches) > 1:
        raise ValueError("Duplicate Potent as a Pony Deathtrap damage preview")
    if damage_matches:
        old = rows[damage_matches[0]]
        changed |= old.EffectTarget != damage_preview.EffectTarget
        changed |= any(getattr(old, field).BaseValueConstant != PONY_DAMAGE_PER_RANK
                       or getattr(old, field).BaseValueScaleConstant != 1.
                       or getattr(old, field).BaseValueAttribute is not None
                       or getattr(old, field).InitializationDefinition is not None
                       for field in ("BaseModifierValue", "PerGradeUpgrade"))
        rows[damage_matches[0]] = damage_preview
    else:
        rows.append(damage_preview)
        changed = True
    if changed:
        definition.SkillEffectDefinitions = rows
        _signatures.clear()
    presentations = [item for item in definition.SkillEffectPresentations if item != stat]
    if presentation not in presentations:
        presentations.append(presentation)
    if damage_stat not in presentations:
        presentations.append(damage_stat)
    if list(definition.SkillEffectPresentations) != presentations:
        definition.SkillEffectPresentations = presentations
    definition.SkillDescription = ("Increases [skill]Deathtrap's Maximum Health[-skill] and [skill]Damage[-skill]. "
        "While Deathtrap is active, some of the damage you would take is transferred to him.")
    register_tuned_skill(POTENT_PONY)
    _pony_definition_id, _pony_skill_source = int(definition._get_address()), skill_source
    _pony_pending = False
    key = "Potent as a Pony configured"
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.info("[GaigeRebalance] Potent as a Pony configured: +10% Deathtrap health, +4% Deathtrap damage and 5% damage transfer per rank; no Gaige health bonus")
    return True








def _pony_error(exc: Exception) -> None:
    key = "Potent as a Pony: " + type(exc).__name__
    if key not in _reported:
        _reported.add(key)
        unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))


def _pony_pet(controller: Any, pawn: Any, world: Any, *, require_damageable: bool = True) -> Any | None:
    action = getattr(pawn, "MyActionSkill", None)
    if (action is None or action.bDeleteMe or action.WorldInfo != world
            or controller not in (getattr(action,"MyController",None),getattr(action,"MyWillowPC",None))):
        return None
    pet = getattr(action, "DeathTrap", None)
    if (pet is None or pet.bDeleteMe or pet.WorldInfo != world or pet.PlayerMaster != controller
            or (require_damageable and not pet.bCanBeDamaged) or float(pet.GetHealth()) <= 0.):
        return None
    return pet


def _transfer_pony_hit(pawn: Any, pet: Any, damage_type: Any, attacker_ref: Any,
                       location: Any, amount: float, identity: Any) -> float:
    pawn_ref = WeakPointer(pawn)
    pipeline = pawn.GetDamagePipeline(InDamageTypeDef=damage_type, InImpactDef=None,
        inCanHitFriendly=True, InHitObject=pet)
    if pipeline is None:
        return 0.
    attacker = attacker_ref() if attacker_ref is not None else None
    if attacker is not None and attacker.bDeleteMe:
        attacker = None
    scope = dict(pipeline=int(pipeline._get_address()), target=int(pet._get_address()),
        owner=int(attacker._get_address()) if attacker is not None else 0, type=damage_type,
        expected=amount, claimed=False, cancelled=False, dealt=0., preserve_bypass=True)
    _pony_transfers.append(scope)
    try:
        pet.TakeDamage(Damage=amount, InstigatedBy=attacker, HitLocation=location,
            Momentum=unrealsdk.make_struct("Vector", X=0., Y=0., Z=0.), DamageType=_pony_skill_source,
            HitInfo=unrealsdk.make_struct("TraceHitInfo"), DamageCauser=None, Pipeline=pipeline)
        return float(scope['dealt']) if not scope['cancelled'] else 0.
    finally:
        _pony_transfers.pop()
        live = pawn_ref()
        if (not scope['cancelled'] and live is not None and not live.bDeleteMe and live.WorldInfo is not None
                and not live.WorldInfo.bDeleteMe and int(live.WorldInfo._get_address()) == identity[1]):
            live.ReleaseDamagePipeline(Pipeline=pipeline)


@hook("WillowGame.WillowDamagePipeline:AdjustDamage", Type.PRE)
def redirect_pony_damage(pipeline: Any, args: Any, _ret: Any, func: Any) -> Any:
    if _pony_source_ref is None or _pony_frames or _pony_transfers:
        return None
    try:
        source = _pony_source_ref()
        controller = source.SkillInstigator if source is not None else None
        if controller is None or args.InDamagedActor is None or args.InDamagedActor != controller.Pawn:
            return None
        rank = _damage_rank(source, controller, _pony_definition_id)
        context = _context(controller)
        damage_type = pipeline.GetDamageTypeDef()
        if (rank <= 0 or context is None or damage_type is None or damage_type.IsHealingDamageType()
                or not math.isfinite(float(args.IncomingDamage)) or float(args.IncomingDamage) <= 0.):
            return None
        world, pawn, identity = context
        pet = _pony_pet(controller,pawn,world)
        if pet is None or pawn.IsInjuredDead():
            return None
        player_ref, pawn_ref, pet_ref = WeakPointer(controller), WeakPointer(pawn), WeakPointer(pet)
        attacker_ref = WeakPointer(args.InDamageInstigator) if args.InDamageInstigator is not None else None
        location = copy.copy(pawn.Location)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _pony_error(exc)
        return None
    frame: dict[str, Any] = dict(cancelled=False)
    _pony_frames.append(frame)
    try:
        with unrealsdk.hooks.prevent_hooking_direct_calls():
            native = func(args)
        shield_after, correction = None, False
        try:
            controller, pawn, pet = player_ref(), pawn_ref(), pet_ref()
            if frame['cancelled'] or controller is None or pawn is None or pet is None:
                return Block, native
            current = _context(controller)
            if current is None or current[2] != identity or _pony_pet(controller,pawn,current[0]) != pet:
                return Block, native
            health, shield = float(native.FinalDamage), float(native.DamageDealtToShields)
            total = health + shield
            if health < 0. or shield < 0. or not math.isfinite(total) or total <= 0.:
                return Block, native
            requested = total * min(1., max(0., .05*rank))
            transferred = _transfer_pony_hit(pawn,pet,damage_type,attacker_ref,location,requested,identity)
            if frame['cancelled'] or transferred <= 0.:
                return Block, native
            controller, pawn = player_ref(), pawn_ref()
            current = _context(controller)
            if pawn is None or current is None or current[2] != identity:
                return Block, native
            remaining = 1.-min(total,transferred)/total
            summary = copy.copy(native)
            summary.FinalDamage, summary.DamageDealtToShields = health*remaining, shield*remaining
            summary.bWasOneShotKill = float(summary.PreviousHealth)>0. and summary.FinalDamage>=float(summary.PreviousHealth)
            shield_after = float(pawn.GetShieldStrength())
            pipeline.DamageSummary = summary
            if shield > 0.:
                correction = True
                pawn.SetShieldStrength(shield_after + shield - summary.DamageDealtToShields)
            return Block, summary
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            try:
                pawn = pawn_ref()
                if not frame['cancelled'] and pawn is not None and not pawn.bDeleteMe:
                    if correction and shield_after is not None:
                        pawn.SetShieldStrength(shield_after)
                    pipeline.DamageSummary = native
            except (AttributeError, TypeError, ValueError, RuntimeError) as cleanup:
                _pony_error(cleanup)
            _pony_error(exc)
            return Block, native
    finally:
        _pony_frames.pop()


def _damage_rank(source: Any, controller: Any, definition_id: int) -> int:
    if (source is None or source.Definition is None or source.SkillInstigator != controller
            or int(source.Definition._get_address()) != definition_id
            or source.SkillState != unrealsdk.find_enum("ESkillState").SKILL_Active):
        return 0
    return max(0,int(source.Grade))


def _context(controller: Any, *, local_verified: bool = False) -> tuple[Any, Any, tuple[int, int, int]] | None:
    if (controller is None or controller.bDeleteMe or _path(controller.PlayerClass) != GAIGE_CLASS
            or (not local_verified and controller != get_pc(possibly_loading=True))
            or int(controller.Role) != int(unrealsdk.find_enum("ENetRole").ROLE_Authority)):
        return None
    world, pawn = controller.WorldInfo, controller.Pawn
    if (world is None or world.bDeleteMe or world.Pauser or pawn is None or pawn.bDeleteMe
            or pawn.Controller != controller):
        return None
    identity = (int(controller._get_address()), int(world._get_address()), int(pawn._get_address()))
    return world, pawn, identity


def _layout(row: Any) -> tuple[Any, ...]:
    return tuple(getattr(row, name, None) for name in (
        "AttributeToModify", "EffectTarget", "ModifierType", "TargetInstanceDataName", "TargetCriteria"))


def _refresh_skill_effects(controller: Any, identity: tuple[int, int, int]) -> None:
    """Native Grade includes the current class mod; never add equipment points again."""
    global _mind_source_ref, _cooler_source_ref, _android_source_ref
    global _typecast_source_ref
    global _outburst_source_ref
    global _sterner_source_ref
    global _pep_source_ref
    global _gorilla_source_ref, _gorilla_owner_id
    global _cherry_source_ref
    global _burn_source_ref, _ee_source_ref, _pony_source_ref, _sparkle_source_ref
    manager = controller.GetSkillManager()
    if manager is None or getattr(manager, "bUpdatingSkills", False):
        return
    inventory = getattr(controller.Pawn, "InvManager", None)
    equipment = inventory.GetCurrentClassMod() if inventory is not None else None
    equipment_id = int(equipment._get_address()) if equipment is not None else 0
    paths: dict[int, str | None] = {}
    eligible, ranks = [], {}
    _mind_source_ref = _cooler_source_ref = _android_source_ref = None
    _sterner_source_ref = None
    _pep_source_ref = None
    _gorilla_source_ref, _gorilla_owner_id = None, 0
    _cherry_source_ref = None
    _burn_source_ref = None
    _ee_source_ref = None
    _pony_source_ref = None
    _sparkle_source_ref = None
    _typecast_source_ref = None
    _outburst_source_ref = None
    skills = tuple(manager.ActiveSkills)
    for skill in skills:
        definition = skill.Definition
        if definition is None or skill.SkillInstigator != controller:
            continue
        address = int(definition._get_address())
        if address not in paths:
            paths[address] = _path(definition)
        path = paths[address]
        if path not in TUNED_SKILLS:
            continue
        grade = max(0, int(skill.Grade))
        if path is not None:
            ranks[path] = max(ranks.get(path, 0), grade)
        if path == TWENTY_PERCENT_COOLER and grade > 0:
            _cooler_source_ref = WeakPointer(skill)
        if path == SHOCK_STORM and grade > 0:
            _mind_source_ref = WeakPointer(skill)
        if path == MADE_OF_STERNER_STUFF and grade > 0:
            _sterner_source_ref = WeakPointer(skill)
        if path == MORE_PEP and grade > 0:
            _pep_source_ref = WeakPointer(skill)
        if path == FIVE_GORILLAS and grade > 0:
            _gorilla_source_ref, _gorilla_owner_id = WeakPointer(skill), identity[0]
        if path == ELECTRIC_CHERRY and grade > 0:
            _cherry_source_ref = WeakPointer(skill)
        if path == ELECTRICAL_BURN and grade > 0:
            _burn_source_ref = WeakPointer(skill)
        if path == EVIL_ENCHANTRESS and grade > 0:
            _ee_source_ref = WeakPointer(skill)
        if path == POTENT_PONY and grade > 0:
            _pony_source_ref = WeakPointer(skill)
        if path == MAKE_IT_SPARKLE and grade > 0:
            _sparkle_source_ref = WeakPointer(skill)
        if path == TYPECAST and grade > 0:
            _typecast_source_ref = WeakPointer(skill)
        if path == ANNOYED_ANDROID and grade > 0:
            _android_source_ref = WeakPointer(skill)
        if path == OUTBURST and grade > 0:
            _outburst_source_ref = WeakPointer(skill)
        eligible.append(skill)
    _effective_ranks.clear()
    _effective_ranks.update(ranks)
    _update_outburst_cap()
    if _sync_android_buff(controller, manager, skills, identity):
        return
    if _sync_mind(controller, manager, skills, identity):
        return
    if _sync_sterner(controller, manager, skills, identity):
        return
    if _sync_burn_buff(controller, manager, skills, identity):
        return
    seen: set[int] = set()
    none_target = unrealsdk.find_enum("EEffectTarget").TARGET_None
    active_state = unrealsdk.find_enum("ESkillState").SKILL_Active
    for skill in eligible:
        definition = skill.Definition
        address = int(skill._get_address())
        seen.add(address)
        if int(skill.Grade) <= 0:
            _signatures.pop(address, None)
            continue
        signature = (equipment_id, int(definition._get_address()), int(skill.Grade), int(skill.SkillState))
        if _signatures.get(address) == signature:
            continue
        expected = [row for row in definition.SkillEffectDefinitions
                    if row.AttributeToModify is not None and row.EffectTarget != none_target]
        current = list(skill.SkillEffects)
        gameplay = [(index, row) for index, row in enumerate(current)
                    if row.EffectData.AttributeToModify is not None and row.EffectData.EffectTarget != none_target]
        if tuple(_layout(row.EffectData) for _, row in gameplay) != tuple(_layout(row) for row in expected):
            player_ref, skill_ref = WeakPointer(controller), WeakPointer(skill)
            active = skill.SkillState == active_state
            previous = [copy.copy(row) for row in current]

            def resolve() -> Any | None:
                player, live = player_ref(), skill_ref()
                if player is None or live is None or _owner != identity:
                    return None
                context = _context(player)
                if (context is None or context[2] != identity or live.SkillInstigator != player
                        or live.Definition != definition):
                    _reset()
                    return None
                return live

            modes = unrealsdk.find_enum("EAdjustModifierMode")
            if active:
                skill.AdjustModifiers(modes.WILLOW_ADJUST_RemoveModifer, True)
            live = resolve()
            if live is None:
                return
            try:
                live.SkillEffects = []
                live.BuildSkillEffects()
            except (AttributeError, TypeError, ValueError, RuntimeError):
                live = resolve()
                if live is not None:
                    live.SkillEffects = previous
                raise
            finally:
                live = resolve()
                if live is not None and active and live.SkillState == active_state:
                    live.AdjustModifiers(modes.WILLOW_ADJUST_InitialAddModifer, False)
            live = resolve()
            if live is not None:
                live.bForceRefreshModifiersNextTick = True
                _signatures[address] = signature
            return  # Do not continue the native snapshot after effect callbacks.
        if current:
            updated = [copy.copy(row) for row in current]
            for (index, _), data in zip(gameplay, expected):
                updated[index].EffectData = copy.copy(data)
            skill.SkillEffects = updated
        skill.bForceRefreshModifiersNextTick = True
        _signatures[address] = signature
    for address in set(_signatures) - seen:
        del _signatures[address]


def _report_slow_maintenance(started: float, checkpoints: Any) -> None:
    global _maintenance_slow_next
    finished = time.monotonic()
    if finished - started < .100 or finished < _maintenance_slow_next:
        return
    _maintenance_slow_next = finished + 30.
    previous, sections = started, []
    for label, ended in checkpoints:
        sections.append(f"{label}={(ended-previous)*1000.:.1f}ms")
        previous = ended
    unrealsdk.logging.info(f"[GaigeRebalance][SlowMaintenance] total={(finished-started)*1000.:.1f}ms; "
        + ", ".join(sections))


@hook("WillowGame.WillowPlayerController:PlayerTick", Type.POST)
def maintain_skills(controller: Any, _args: Any, _ret: Any, _func: Any) -> None:
    global _owner, _next_refresh
    if not TUNED_SKILLS and not (_robot_pending or _myelin_pending or _wires_pending or _cooking_pending or _fancy_pending or _better_pending or _sterner_pending or _upshot_pending or _pep_pending or _gorilla_pending or _cooler_pending or _unstoppable_pending or _smaller_pending or _preshrunk_pending or _anarchy_pending or _android_pending or _cherry_pending or _burn_pending or _ee_pending or _discord_pending or _pony_pending or _sparkle_pending or _claws_pending or _storm_pending or _clap_pending or _deathtrap_pending or _deathtrap_attacks_pending or _outburst_pending or _buck_pending or _discord_bonuses_pending or _elemental_passives_pending or _typecast_pending or _dfa_pending):
        return
    if _robot_summon_pending is not None:
        _finish_robot_summon(controller)
    _process_mind_shock(controller)
    _process_outburst_generation(controller)
    _process_burn_damage(controller)
    _process_enchantress_hits(controller)
    _process_buck_restore(controller)
    _process_clap_rescue(controller)
    _sync_sparkle_buff(controller)
    now = time.monotonic()
    if now < _next_refresh:
        return
    checkpoints = []
    try:
        if controller is None or controller != get_pc(possibly_loading=True):
            return
        _next_refresh = now + REFRESH_INTERVAL
        world = controller.WorldInfo
        if world is not None and not world.bDeleteMe and world.Pauser:
            return  # The paused world still owns its buffs and native definitions.
        context = _context(controller, local_verified=True)
        if context is None:
            _reset()
            _next_refresh = now + REFRESH_INTERVAL
            return
        identity = context[2]
        if _owner != identity:
            _reset()
            _owner = identity
        if _robot_pending:
            _configure_robot_rampage()
        if _myelin_pending:
            _configure_myelin()
        _maintain_wires()
        if _cooking_pending:
            _configure_cooking()
        if _fancy_pending:
            _configure_fancy()
        if _better_pending:
            _configure_better_half()
        if _sterner_pending:
            _configure_sterner()
        if _upshot_pending:
            _configure_upshot()
        if _pep_pending:
            _configure_more_pep()
        if _gorilla_pending:
            _configure_gorillas()
        if _cooler_pending:
            _configure_cooler()
        if _unstoppable_pending:
            _configure_unstoppable()
        if _smaller_pending:
            _configure_smaller()
        if _preshrunk_pending:
            _configure_preshrunk()
        if _anarchy_pending:
            _configure_anarchy()
        if _android_pending:
            _configure_android()
        if _cherry_pending:
            _configure_cherry()
        if _burn_pending:
            _configure_electrical_burn()
        if _ee_pending:
            _configure_enchantress()
        if _discord_pending:
            _configure_discord()
        if _discord_bonuses_pending:
            _configure_discord_bonuses()
        if _claws_pending:
            _configure_claws()
        if _storm_pending:
            _configure_storm()
        if _clap_pending:
            _configure_clap_rescue()
        if _dfa_pending:
            _configure_death_from_above()
        if _deathtrap_pending:
            _configure_deathtrap()
        if _deathtrap_attacks_pending:
            _configure_deathtrap_attacks()
        if _outburst_pending:
            _configure_outburst()
        if _buck_pending:
            _configure_buck_up()
        if _elemental_passives_pending:
            _configure_elemental_passives()
        if _typecast_pending:
            _configure_typecast()
        if _pony_pending:
            _configure_pony()
        if _sparkle_pending:
            _configure_sparkle()
        _next_refresh = now + REFRESH_INTERVAL
        if _owner != identity:
            return  # Registering a newly loaded definition invalidated this snapshot.
        checkpoints.append(("configuration", time.monotonic()))
        _refresh_deathtrap_scaling(controller, context)
        checkpoints.append(("deathtrap", time.monotonic()))
        if TUNED_SKILLS:
            _refresh_skill_effects(controller, identity)
            checkpoints.append(("class_mods", time.monotonic()))
            _sync_burn_hud(controller)
            checkpoints.append(("burn_hud", time.monotonic()))
            _sync_burn_hud(controller, sterner=True)
            checkpoints.append(("sterner_hud", time.monotonic()))
            _sync_burn_hud(controller, sparkle=True)
            checkpoints.append(("sparkle_hud", time.monotonic()))
            _sync_burn_hud(controller, mind=True)
            checkpoints.append(("mind_hud", time.monotonic()))
            _sync_burn_hud(controller, android=True)
            _sync_clap_hud(controller)
            _sync_buck_hud(controller)
            checkpoints.append(("clap_hud", time.monotonic()))
        if _owner == identity and controller.Pawn == context[1] and not context[1].bDeleteMe:
            _update_helping_hand_regeneration(controller, context)
    except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
        _next_refresh = now + REFRESH_INTERVAL
        key = "Class-mod maintenance: " + type(exc).__name__
        if key not in _reported:
            _reported.add(key)
            unrealsdk.logging.error("[GaigeRebalance] " + key + ": " + str(exc))
    finally:
        _report_slow_maintenance(now, checkpoints)


@hook("WillowGame.PlayerSkillTree:Initialize", Type.PRE)
def prepare_skills(_tree: Any, args: Any, _ret: Any, _func: Any) -> None:
    path = _path(getattr(args, "SkillTreeDef", None))
    if path is not None and path.startswith("GD_Tulip_Mechro"):
        _reset()
        _prepare_class_mods()
        try:
            _configure_robot_rampage()
            _configure_myelin()
            _configure_wires()
            _configure_cooking()
            _configure_fancy()
            _configure_better_half()
            _configure_sterner()
            _configure_upshot()
            _configure_more_pep()
            _configure_gorillas()
            _configure_cooler()
            _configure_unstoppable()
            _configure_smaller()
            _configure_preshrunk()
            _configure_anarchy()
            _configure_android()
            _configure_cherry()
            _configure_electrical_burn()
            _configure_enchantress()
            _configure_discord()
            _configure_discord_bonuses()
            _configure_claws()
            _configure_storm()
            _configure_clap_rescue()
            _configure_death_from_above()
            _configure_deathtrap()
            _configure_deathtrap_attacks()
            _configure_outburst()
            _configure_buck_up()
            _configure_elemental_passives()
            _configure_typecast()
            _configure_pony()
            _configure_sparkle()
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            unrealsdk.logging.error("[GaigeRebalance] Could not configure skills: " + str(exc))


@hook("WillowGame.WillowPlayerController:PreClientTravel", Type.PRE)
@hook("WillowGame.WillowPlayerController:Destroyed", Type.PRE)
def suspend_skills(controller: Any, _args: Any, _ret: Any, _func: Any) -> None:
    if controller is not None and _owner is not None and int(controller._get_address()) == _owner[0]:
        if str(getattr(getattr(_func, "func", None), "Name", "")) == "PreClientTravel":
            try:
                _cleanup_android_buff(controller)
                _cleanup_burn_buff(controller)
                _cleanup_sterner(controller)
            except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
                _sterner_error(exc)
        _reset()


def _enable() -> None:
    _reset()
    _reported.clear()
    _prepare_class_mods()
    unrealsdk.logging.info("[GaigeRebalance] 1.0 enabled")


def _disable() -> None:
    if _android_helper_ref is not None:
        try:
            _cleanup_android_buff(get_pc(possibly_loading=True))
        except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
            _android_error(exc)
    if _burn_helper_ref is not None:
        try:
            _cleanup_burn_buff(get_pc(possibly_loading=True))
        except (AttributeError,TypeError,ValueError,RuntimeError) as exc:
            _burn_error(exc)
    if _sterner_helper_ref is not None:
        try:
            _cleanup_sterner(get_pc(possibly_loading=True))
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            _sterner_error(exc)
    _reset()


mod = build_mod(hooks=[arm_buck_restore, begin_claws_ffyl_delay, finish_claws_ffyl_delay, begin_android_reload, begin_android_completion, finish_android_completion, begin_robot_summon, prepare_class_mod_item, prepare_skills, maintain_skills, suspend_skills, begin_cooking_reload, finish_cooking_reload,
    begin_sterner_damage, finish_sterner_damage, begin_pep_status, finish_pep_status,
    begin_gorilla_damage, finish_gorilla_damage, begin_cherry_nova, confirm_outburst_damage, finish_cherry_nova,
    begin_enchantress_hit, finish_enchantress_hit, normalize_enchantress_shock, redirect_pony_damage,
    begin_typecast_gain, finish_typecast_gain, publish_typecast_gain, gate_outburst_compare, limit_outburst_visual, finish_outburst_visual, observe_outburst_emitter, begin_outburst_shot, confirm_outburst_shot,
    finish_outburst_shot, bind_outburst_projectile, record_outburst_light_launch, begin_outburst_bullet, finish_outburst_bullet, latch_anarchy_reload, arm_clap_rescue, suppress_original_clap],
                commands=[], keybinds=[], options=[], on_enable=_enable, on_disable=_disable)
