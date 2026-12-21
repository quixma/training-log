from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field
from datetime import date

class ThrowingLogDrillEntry(BaseModel):
    implement_type: Optional[Literal["baseball", "plyo", "softball", "club", "football", "javelin"]] = None
    throw_type: Optional[Literal["warmup", "regular", "working_set", "high_intensity", "bullpen_high_intent"]] = None
    ball_weight: Optional[str] = None
    throw_count: Optional[Annotated[int, Field(gt= 0)]] = None

class ThrowingLogVeloEntry(BaseModel):
    constraint_name: Optional[str] = None
    ball_weight: Optional[str] = None
    velo_range: Optional[str] = None

class ThrowingLogModel(BaseModel):
    date: date
    throwing_block: Literal["deload", "on_ramp", "velo_phase", "pre_season", "in_season", "return_to_throw"]
    session_type: Literal["recovery", "recovery+", "game_prep", "hybrid_a", "hybrid_b_pitching", "hybrid_b_delivery", "extension_day", "mound_blend", "plyo_velo", "pitch_design", "command_training", "bullpen", "live_abs"]
    body_weight: Optional[Annotated[float, Field(gt= 0)]] = None
    total_throws: Optional[Annotated[int, Field(ge = 0)]] = None
    non_baseball_throws: Optional[Annotated[int, Field(ge = 0)]] = None
    plyo_throws: Optional[Annotated[int, Field(ge = 0)]] = None
    working_set_throws: Optional[Annotated[int, Field(ge = 0)]] = None
    high_intent_throws: Optional[Annotated[int, Field(ge = 0)]] = None
    adjusted_throws: Optional[Annotated[float, Field(ge = 0)]] = None
    max_velo: Optional[Annotated[float, Field(gt= 0)]] = None
    acr: Optional[float] = None
    rpe: Optional[Annotated[float, Field(ge= 1, le=10)]] = None
    arm_readiness: Optional[Annotated[float, Field(ge= 1, le=10)]] = None
    notes: Optional[str] = None
    drills: list[ThrowingLogDrillEntry]
    velos: list[ThrowingLogVeloEntry] = []

class ThrowingPlanPrethrowDrillEntry(BaseModel):
    drill_name: Optional[str]
    drill_type: Optional[Literal['Medball', 'CVB', 'AB', 'Club', 'Plyo']]

class ThrowingPlanPlyoDrillEntry(BaseModel):
    drill_name: Optional[str] = None
    ball_weight: Optional[str] = None
    target_velo: Optional[str] = None
    throw_count: Optional[str] = None
    drill_notes: Optional[str] = None

class ThrowingPlanCatchDrillEntry(BaseModel):
    drill_name: Optional[str] = None
    ball_weight: Optional[str] = None
    target_velo: Optional[str] = None
    throw_count: Optional[str] = None
    drill_notes: Optional[str] = None

class ThrowingPlanDrillEntry(BaseModel):
    drill_name: Optional[str] = None
    drill_type: Optional[Literal['Plyo', 'Mound_Plyo', 'Implement', 'Throwing']] = None
    ball_weight: Optional[str] = None
    target_velo: Optional[str] = None
    throw_count: Optional[str] = None
    drill_notes: Optional[str] = None

class ThrowingPlanModel(BaseModel):
    date: date
    throwing_block: Literal['deload', 'on_ramp', 'velo_phase', 'pre_season', 'in_season', 'return_to_throw']
    monday: Optional[str] = None
    tuesday: Optional[str] = None
    wednesday: Optional[str] = None
    thursday: Optional[str] = None
    friday: Optional[str] = None
    saturday: Optional[str] = None
    sunday: Optional[str] = None
    throwing_notes: Optional[str]
    pitching_notes: Optional[str]
    mental_notes: Optional[str]
    prethrow_notes: Optional[str]
    drill_notes: Optional[str]
    prethrow_drills: list[ThrowingPlanPrethrowDrillEntry]
    plyo_drills: list[ThrowingPlanPlyoDrillEntry] = []
    catch_drills: list[ThrowingPlanCatchDrillEntry] = []
    drills: list[ThrowingPlanDrillEntry] = []

class UpdateThrowingPlanModel(BaseModel):
    monday: Optional[str] = None
    tuesday: Optional[str] = None
    wednesday: Optional[str] = None
    thursday: Optional[str] = None
    friday: Optional[str] = None
    saturday: Optional[str] = None
    sunday: Optional[str] = None
    throwing_notes: Optional[str] = None
    pitching_notes: Optional[str] = None
    mental_notes: Optional[str] = None
    drill_notes: Optional[str] = None
    plyo_drills: list[ThrowingPlanPlyoDrillEntry] = []
    catch_drills: list[ThrowingPlanCatchDrillEntry] = []

class PlayerGoalsModel(BaseModel):
    date: date
    plan_type: Literal['pitching', 'workout']
    pitching: Optional[str]
    arsenal: Optional[str]
    delivery: Optional[str]
    execution: Optional[str]
    gym: Optional[str]
    back: Optional[str]
    nutrition: Optional[str]

#every field defaults, unlike WeightLogModel below: _clean_weight_rows preserves only the
#keys the client actually sent, so an entry legitimately arrives without ex_block or
#sets_reps_rx. Without defaults pydantic treats Optional as required and rejects it.
class WeightLogEntry(BaseModel):
    ex_block: Optional[str] = None
    ex_name: Optional[str] = None
    sets_reps_rx: Optional[str] = None
    sets_reps_done: Optional[str] = None
    #numeric so tonnage and progression math stay possible; weight_note carries
    #everything a number cannot, like bw+25 or red band
    weight_value: Optional[float] = None
    weight_note: Optional[str] = None

class WeightLogModel(BaseModel):
    daily_workout_id: int
    date_completed: date
    workout_name: Optional[str]
    workout_type: Literal['Lift', 'Armcare', 'Back/Core', 'Individual Workout', 'Mobility', 'Conditioning']
    exercises: list[WeightLogEntry]

class WorkoutNotesModel(BaseModel):
    date: date
    notes: Optional[str]

class WeeklyTargetsModel(BaseModel):
    date: date
    lift: Annotated[int, Field(ge=0)] = 0
    armcare: Annotated[int, Field(ge=0)] = 0
    back: Annotated[int, Field(ge=0)] = 0
    conditioning: Annotated[int, Field(ge=0)] = 0

class WorkoutExerciseEntry(BaseModel):
    ex_block: Optional[str]
    ex_name: Optional[str]
    sets_reps: Optional[str]
    ex_notes: Optional[str]

class UpdateWorkoutModel(BaseModel):
    id: int
    date: date
    workout_type: Literal['Lift', 'Armcare', 'Back/Core', 'Individual Workout', 'Mobility', 'Conditioning']
    workout_name: Optional[str]
    notes: Optional[str]
    exercises: list[WorkoutExerciseEntry]

class UpdateWarmupModel(BaseModel):
    id: int
    date: date
    name: Optional[str]
    rollout_ex: Optional[str]
    spine_ex: Optional[str]
    hip_ex: Optional[str]
    shoulder_ex: Optional[str]
    arm_ex: Optional[str]
    dynamic_ex: Optional[str]
    notes: Optional[str]

class ThrowingDayDrillEntry(BaseModel):
    drill_name: Optional[str]
    ball_weight: Optional[str]
    throw_count: Optional[str]
    drill_notes: Optional[str]

class UpdateThrowingDayModel(BaseModel):
    id: int
    date: date
    day_name: Optional[str]
    session_type: Literal["recovery", "recovery+", "game_prep", "hybrid_a", "hybrid_b_pitching", "hybrid_b_delivery", "extension_day", "mound_blend", "plyo_velo", "pitch_design", "command_training", "bullpen", "live_abs"]
    notes: Optional[str]
    plyo_drills: list[ThrowingDayDrillEntry]
    throwing_drills: list[ThrowingDayDrillEntry]

#saving an edited record under a new name or date inserts one, so the payload is the
#update shape minus the id. these override that one field rather than repeat the rest
class NewWorkoutModel(UpdateWorkoutModel):
    id: Optional[int] = None

class NewWarmupModel(UpdateWarmupModel):
    id: Optional[int] = None

class NewThrowingDayModel(UpdateThrowingDayModel):
    id: Optional[int] = None
