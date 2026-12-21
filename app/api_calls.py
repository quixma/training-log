from app import app
from app.input_validation import UpdateThrowingPlanModel, PlayerGoalsModel, UpdateWorkoutModel, UpdateWarmupModel, UpdateThrowingDayModel, WorkoutNotesModel, WeeklyTargetsModel, WeightLogModel, NewWorkoutModel, NewWarmupModel, NewThrowingDayModel
from app.models import get_db_connection, get_warmup_by_name, get_workout_by_name, get_workout_names, WORKOUT_TYPES, get_weight_log, get_previous_weight_log
from app.models import CALENDAR_ORDER_BY
from app.models import get_throwing_day_by_name, get_bodyNotes, get_workoutLogNotes, get_throwing_workouts_by_name, get_warmup_names
from app.models import get_workout_notes, get_weekly_targets, get_player_goals, split_throwing_plan_drills, break_sentences, THROWING_PLAN_DAYS
from app.models import get_workout_for_edit, get_warmup_for_edit, get_throwing_day_for_edit
from app.models import update_workout, update_warmup, update_throwing_day, save_weight_log
from app.models import create_workout, create_warmup, create_throwing_day
from app.models import delete_workout, delete_warmup, delete_throwing_day, blank_to_none
from app.models import OUTING_REPORT_FOLDER, OUTING_SPLIT_COLUMNS, OUTING_MVMT_COLUMNS, OUTING_STRIKES_COLUMNS
from app.models import OUTING_MISS_COLUMNS, OUTING_DAMAGE_COLUMNS, OUTING_SUMMARY_COLUMNS
from app.models import read_outing_postgame_report, outing_table, outing_grouped_table, read_outing_pbp, round_throws
from pydantic import ValidationError
from flask import jsonify, request, url_for, redirect, render_template
import os
import pandas as pd
import math
import numpy as np
import subprocess
from datetime import datetime
from config import Config

#-----------BULLPEN REPORT------------
@app.route('/api/report_data', methods = ["POST"])
def report_data():
    data = request.get_json()
    file = data.get('file')
    folder_path = Config.BULLPEN_UPLOAD_FOLDER
    file_path = os.path.join(folder_path, file)
    file_data = pd.read_csv(file_path)
    
    #clean up data file
    df = file_data.drop(columns=['PitcherId',"Time", "PitcherThrows", "PitcherSet", 'PitcherTeam', 'PitcherSet', 'PitchSession', 'Flag', 'ZoneSpeed', 'ZoneTime', 'pfxx','pfxz',
                                'x0','y0','z0',	'vx0','vy0','vz0','ax0','ay0','az0','PlayID','CalibrationId','EffVelocity','PracticeType','Device','Direction','BatterId','Batter',	
                                'HitSpinRate','HitType','ExitSpeed','BatterSide','Angle','PositionAt110X','PositionAt110Y',	'PositionAt110Z','Distance','LastTrackedDistance','HangTime','Bearing','ContactPositionX','ContactPositionY','ContactPositionZ','SpinAxis3dTransverseAngle','SpinAxis3dLongitudinalAngle','SpinAxis3dActiveSpinRate','SpinAxis3dTilt'])
    #avgs for table data
    pitchtype_values = []
    pitchTypesList = df.TaggedPitchType.unique() #gets each pitch type thrown in bullpen
    for pitchType in pitchTypesList:
        AvgVelo = round(df.loc[df['TaggedPitchType'] == pitchType, "RelSpeed"].mean(skipna = True),1)
        AvgIVB = round(df.loc[df['TaggedPitchType'] == pitchType, "InducedVertBreak"].mean(skipna = True),1)
        AvgHB = round(df.loc[df['TaggedPitchType'] == pitchType, "HorzBreak"].mean(skipna = True),1)
        AvgRH = round(df.loc[df['TaggedPitchType'] == pitchType, "RelHeight"].mean(skipna = True),1)
        AvgRelSide = round(df.loc[df['TaggedPitchType'] == pitchType, "RelSide"].mean(skipna = True),1)
        AvgExt = round(df.loc[df['TaggedPitchType'] == pitchType, "Extension"].mean(skipna=True),1)
        AvgSR = round(df.loc[df['TaggedPitchType'] == pitchType, "SpinRate"].mean(skipna = True),0)
        AvgSE = round(df.loc[df['TaggedPitchType'] == pitchType, "SpinAxis3dSpinEfficiency"].mean(skipna = True) * 100,1)
        AvgSpinAxis = round(df.loc[df['TaggedPitchType'] == pitchType, "SpinAxis"].mean(skipna = True),0)
        
        MaxVelo= round(df.loc[df['TaggedPitchType'] == pitchType, "RelSpeed"].max(skipna = True),1)
        MinVelo= round(df.loc[df['TaggedPitchType'] == pitchType, "RelSpeed"].min(skipna = True),1)
        MaxIVB= round(df.loc[df['TaggedPitchType'] == pitchType, "InducedVertBreak"].max(skipna = True),1)
        MinIVB= round(df.loc[df['TaggedPitchType'] == pitchType, "InducedVertBreak"].min(skipna = True),1)
        MaxHB= round(df.loc[df['TaggedPitchType'] == pitchType, "HorzBreak"].max(skipna = True),1)
        MinHB= round(df.loc[df['TaggedPitchType'] == pitchType, "HorzBreak"].min(skipna = True),1)
        
        Usage = round(((df['TaggedPitchType'] == pitchType).sum() / len(df.index)) * 100,1)
        
        #calculate spin direction from spin axis in degrees
        if(AvgHB > 0):
            Hour = math.floor((AvgSpinAxis / 30) - 6)
            Minutes = int((((AvgSpinAxis / 30) - 6) - Hour) * 60)
            AvgSpinDir_str = str(Hour) + ":" + str(Minutes)
            
        else:
            Hour = math.floor((AvgSpinAxis / 30) + 6)
            Minutes = int((((AvgSpinAxis / 30) + 6) - Hour) * 60)
            AvgSpinDir_str = str(Hour) + ":" + str(Minutes)
            
        #Creates list of all the data then adds to new list to keep organized by pitch type when adding to df
        pitch_values = [AvgVelo, AvgSR, AvgSpinDir_str, AvgIVB, AvgHB, AvgRH, AvgRelSide, AvgExt, f'{AvgSE}%', f'{Usage}%', MaxVelo, MinVelo, MaxIVB, MinIVB, MaxHB, MinHB]
        pitchtype_values.append(pitch_values)
    
    session_avgs = pd.DataFrame(pitchtype_values, index = pitchTypesList, 
                                columns = ["Velocity", "Spin Rate", "Spin Direction", "Induced Vert Break", "Horz Break", "Rel Height", "Rel Side", "Extension", "Spin Eff", "Usage", "Max Velo", "Min Velo", "Max IVB", "MinIVB", "MaxHB", "MinHB"])
    table_avgs = session_avgs.to_dict(orient="index") #dict with bullpen avgs data
    
    #get pitch by pitch data for movement, release, and strikezone plot
    loc_avgs = pd.DataFrame(index=df['PitchNo'], columns = ['Pitch Type', 'Induced Vert Break', 'Horz Break', 'Rel Height', 'Rel Side','Pitch Loc Height', "Pitch Loc Side"])
    loc_avgs['Pitch Type'] = df['TaggedPitchType'].values
    loc_avgs['Induced Vert Break'] = df['InducedVertBreak'].values
    loc_avgs['Horz Break'] = df['HorzBreak'].values
    loc_avgs['Rel Height'] = df['RelHeight'].values
    loc_avgs['Rel Side'] = df['RelSide'].values
    loc_avgs['Pitch Loc Height'] = df['PlateLocHeight'].values
    loc_avgs['Pitch Loc Side'] = df['PlateLocSide'].values
    
    loc_avgs = loc_avgs.replace({np.nan: None}) #replace naan with none, json doesnt accept naan
    pitch_by_pitch_data_dict = loc_avgs.to_dict(orient='index') #data for each pitch for charts
    
    allData = { #combine into one dict for jsonify
        'pitch_avgs': table_avgs,
        'pitch_by_pitch': pitch_by_pitch_data_dict
        }
    
    return jsonify(allData)

#----------OUTING REPORT--------------
@app.route('/api/outing_report_data', methods = ["POST"])
def outing_report_data():
    data = request.get_json()

    #the three exports are told apart by their header columns rather than by which slot they came from,
    #so the dropdowns can be filled in any order
    files = {}
    for filename in (data.get('file1'), data.get('file2'), data.get('file3')):
        if not filename:
            continue
        path = os.path.join(OUTING_REPORT_FOLDER, filename)
        header_cols = pd.read_csv(path, nrows=0).columns
        if 'playGuid' in header_cols:
            files['pbp'] = path
        elif OUTING_SPLIT_COLUMNS['pitch'] in header_cols:
            files['pitch'] = path
        elif OUTING_SPLIT_COLUMNS['hand'] in header_cols:
            files['hand'] = path

    if 'pbp' not in files or not ('pitch' in files or 'hand' in files):
        return jsonify({"error": "Select the pBp file and at least one postgame report file."}), 400

    #whichever postgame exports were selected; tables for a missing one come back empty
    postgame_dfs = {split: read_outing_postgame_report(files[split]) for split in ('pitch', 'hand') if split in files}

    movement, release, velo, locations_rhh, locations_lhh = read_outing_pbp(files['pbp'])

    return jsonify({
        "summary": outing_table(postgame_dfs['hand'], 'hand', OUTING_SUMMARY_COLUMNS) if 'hand' in postgame_dfs else [],
        "pitch_mvmt": outing_table(postgame_dfs['pitch'], 'pitch', OUTING_MVMT_COLUMNS, include_total = False) if 'pitch' in postgame_dfs else [],
        "strikes": outing_grouped_table(postgame_dfs, OUTING_STRIKES_COLUMNS),
        "miss": outing_grouped_table(postgame_dfs, OUTING_MISS_COLUMNS),
        "damage": outing_grouped_table(postgame_dfs, OUTING_DAMAGE_COLUMNS),
        "movement": movement,
        "release": release,
        "velo": velo,
        "locations_rhh": locations_rhh,
        "locations_lhh": locations_lhh,
    })

#------------THROWING DASHBOARD------------
#── chart data ───────────────────────────────────────────────────────────

#metric -> table it lives on. Doubles as the allowlist that keeps a user-supplied string
#from ever reaching the query as a column name.
INSZN_CHART_METRICS = {
    "body_weight": "throwing_sessions",
    "total_throws": "throwing_sessions",
    "adjusted_throws": "throwing_sessions",
    "working_set_throws": "throwing_sessions",
    "high_intent_throws": "throwing_sessions",
    "non_baseball_throws": "throwing_sessions",
    "plyo_throws": "throwing_sessions",
    "acr": "throwing_sessions",
    "peak_velo_catch": "throwing_sessions",
    "avg_velo": "game_journal",
    "max_velo": "game_journal",
    "ip": "game_journal",
    "game_throws": "game_journal",
}

#metric keys that chart a column of a different name; the SELECT aliases the column back
#to the metric key so the chart JS can keep reading rows as data[metric]
INSZN_CHART_COLUMNS = {
    "peak_velo_catch": "max_velo",
}

#weekly metric -> the throwing_sessions column it sums. Same allowlist role as above.
INSZN_CHART_WEEKLY_METRICS = {
    "totalThrows7d": "total_throws",
    "adjustedThrows7d": "adjusted_throws",
    "workingThrows7d": "working_set_throws",
}

@app.route('/api/inszn_chart_data', methods = ["POST"])
def inszn_chart_data():
    data = request.get_json()
    metric = data.get('metric')

    try:
        days = int(data.get('time'))
    except (TypeError, ValueError):
        return jsonify({"error": "invalid time range"}), 400

    conn= get_db_connection()
    cursor = conn.cursor()
    
    #get last date for queries
    date = cursor.execute('select date from throwing_sessions order by date desc limit 1').fetchone()
    if date is None: #nothing logged yet
        conn.close()
        return jsonify([])

    weekly_column = INSZN_CHART_WEEKLY_METRICS.get(metric)
    if weekly_column is not None:
        weeks = int(days / 7)
        #groups dates as a whole week, listing in dict as the week starting on monday date, calc sum of the column for that week
        #adjusted workload displays as whole throws, so round the weekly sum to the nearest throw
        weekly_sum = (
            f'CAST(round(sum("{weekly_column}")) AS INTEGER)'
            if weekly_column == "adjusted_throws"
            else f'sum("{weekly_column}")'
        )
        total_throws = cursor.execute(f"select DATE(date, 'weekday 0', '-7 days') AS week_start, {weekly_sum} from throwing_sessions GROUP By week_start ORDER By week_start DESC LIMIT ?",(weeks,)).fetchall()
        conn.close()
        throws_dict = {
            metric: [],
            "date": []
            }
        for row in total_throws:
            throws_dict[metric].append(row[1])
            throws_dict["date"].append(row[0])

        return jsonify(throws_dict)
    
    if(metric == 'body_weight'): #2 seperate ways to log bodyweight, mainly for non throw times, or forgetting to log it on one. chart can still render all weights
        bw1= cursor.execute("select date, body_weight from throwing_sessions where body_weight is not null order by date DESC LIMIT ?", (days,)).fetchall()
        bw2 = cursor.execute("select date, bodyweight from workout_log where bodyweight is not null order by date desc LIMIT ?", (days,)).fetchall()
        conn.close()
        
        bw = {
            "date": [],
            "body_weight": []
            }
        for row in bw1:
            bw["date"].append(row[0])
            bw["body_weight"].append(row[1])
            
        for row in bw2:
            bw["date"].append(row[0])
            bw["body_weight"].append(row[1])
        
        return jsonify(bw)
    
    table = INSZN_CHART_METRICS.get(metric)
    if table is None:
        conn.close()
        return jsonify({"error": "unknown metric"}), 400

    #metric/table come from the allowlist above; date and the day offset are bound.
    #an N-day window ending on the anchor date spans anchor-(N-1)
    column = INSZN_CHART_COLUMNS.get(metric, metric)
    results = cursor.execute(
    f'SELECT "{column}" AS "{metric}", date FROM "{table}" '
    f'WHERE date >= date(?, ?) AND "{column}" IS NOT NULL '
    f'ORDER BY date DESC',
    (date[0], f"-{days} days"),).fetchall()
    conn.close()

    rows = [dict(row) for row in results]
    #adjusted workload displays as whole throws, so round old decimal values to the nearest throw
    if metric == "adjusted_throws":
        for row in rows:
            row["adjusted_throws"] = round_throws(row["adjusted_throws"] or 0)

    return jsonify(rows)

@app.route('/api/updateThrowingPlan', methods = ["POST"])
def updateThrowingPlan():
    data = request.get_json()
    throwing_planID = data.get('throwing_planID')
    
    throwing_plan = {
        "monday": data.get('monday'),
        "tuesday": data.get('tuesday'),
        "wednesday": data.get('wednesday'),
        "thursday": data.get('thursday'),
        "friday": data.get('friday'),
        "saturday": data.get('saturday'),
        "sunday": data.get('sunday'),
        "throwing_notes": data.get('throwing_notes'),
        "pitching_notes": data.get('pitching_notes'),
        "mental_notes": data.get('mental_notes'),
        "drill_notes": data.get('drill_notes'),
        "plyo_drills": data.get('plyo_drills') or [],
        "catch_drills": data.get('catch_drills') or [],
        }
    try:
        UpdateThrowingPlanModel(**throwing_plan)
        #proceed to insertion
    except ValidationError as e:
        return jsonify(e.errors()), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    #once a plan is saved with day-by-day entries, retire any legacy throwing_sessions text
    #on that row so clearing the days later cannot resurrect stale pre-migration text.
    #editing only notes/drills on a legacy plan leaves throwing_sessions intact.
    has_any_day = any((throwing_plan[key] or "").strip() for key, _ in THROWING_PLAN_DAYS)
    if has_any_day:
        cursor.execute(
            "UPDATE throwing_plan SET monday = ?, tuesday = ?, wednesday = ?, thursday = ?, friday = ?, saturday = ?, sunday = ?, throwing_sessions = NULL, throwing_notes = ?, pitching_notes = ?, mental_notes = ? WHERE id = ?",
            (throwing_plan['monday'], throwing_plan['tuesday'], throwing_plan['wednesday'], throwing_plan['thursday'],
             throwing_plan['friday'], throwing_plan['saturday'], throwing_plan['sunday'],
             throwing_plan['throwing_notes'], throwing_plan['pitching_notes'], throwing_plan['mental_notes'], throwing_planID),
        )
    else:
        cursor.execute(
            "UPDATE throwing_plan SET monday = ?, tuesday = ?, wednesday = ?, thursday = ?, friday = ?, saturday = ?, sunday = ?, throwing_notes = ?, pitching_notes = ?, mental_notes = ? WHERE id = ?",
            (throwing_plan['monday'], throwing_plan['tuesday'], throwing_plan['wednesday'], throwing_plan['thursday'],
             throwing_plan['friday'], throwing_plan['saturday'], throwing_plan['sunday'],
             throwing_plan['throwing_notes'], throwing_plan['pitching_notes'], throwing_plan['mental_notes'], throwing_planID),
        )

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "No row updated"}), 404

    if 'plyo_drills' in data or 'catch_drills' in data:
        cursor.execute("DELETE FROM throwing_plan_drills WHERE sessionId = ?", (throwing_planID,))
        for drill_type, rows in (('Plyo', throwing_plan['plyo_drills']), ('Throwing', throwing_plan['catch_drills'])):
            for row in rows:
                cleaned = {key: (None if val == "" else val) for key, val in row.items()}
                if not any(cleaned.values()):
                    continue
                cursor.execute(
                    "INSERT INTO throwing_plan_drills (sessionId, drill_name, drill_type, ball_weight, target_velo, throw_count, drill_notes) VALUES (?,?,?,?,?,?,?)",
                    (throwing_planID, cleaned.get("drill_name"), drill_type, cleaned.get("ball_weight"), cleaned.get("target_velo"), cleaned.get("throw_count"), cleaned.get("drill_notes")),
                )

    conn.commit()
    conn.close()
    return jsonify({"status": "update complete"}), 200

@app.route("/api/updateNotes", methods = ["POST"])
def updateNotes():
    data = request.get_json()
    updatedDate = data.get("date")
    notesID = data.get('notesID')
    throwing_notes= data.get("throwing_notes")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("UPDATE throwing_sessions SET date = ?, notes = ? WHERE id = ?",
                   (updatedDate, throwing_notes, notesID))
    conn.commit()
    
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "No row updated"}), 404

    conn.close()
    
    return jsonify({"status": "update complete"}), 200

@app.route("/api/getThrowingNotes", methods = ["POST"])
def getThrowingNotes():
    data = request.get_json()
    date = data.get("date")
    time = data.get("time")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    results = cursor.execute('Select id, date, notes from throwing_sessions Where date <= ? Order by date desc LIMIT ?', (date,time,)).fetchall()
    conn.close()
    
    updated_notes = []
    for row in results:
        notes = row["notes"] or ""
        updated_notes.append({
            "id": row["id"],
            "date": row["date"],
            "notes": notes,
            "notes_html": break_sentences(notes),
    })
    return jsonify([dict(row) for row in updated_notes])

@app.route("/api/getThrowingNotesByDay", methods = ["POST"])
def getThrowingNotesByDay():
    data = request.get_json()
    throwing_day = data.get("day")
    time = data.get("time")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    results = cursor.execute('Select id, date, notes from throwing_sessions Where session_type = ? Order by date desc LIMIT ?', (throwing_day,time,)).fetchall()
    conn.close()
    
    updated_notes = []
    for row in results:
        notes = row["notes"] or ""
        updated_notes.append({
            "id": row["id"],
            "date": row["date"],
            "notes": notes,
            "notes_html": break_sentences(notes),
    })
    return jsonify([dict(row) for row in updated_notes])

@app.route("/api/getGameNotes", methods = ["POST"])
def getGameNotes():
    date = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    results = cursor.execute('select id, date, opponent, subjective_notes, feel_notes, mental_notes, delivery_notes, post_outing_notes from game_journal Where date = ?', (date,)).fetchall()
    conn.close()
    
    updated_game_notes = []
    for row in results:
        s_notes = row['subjective_notes'] or ""
        f_notes = row['feel_notes'] or ""
        m_notes = row['mental_notes'] or ""
        d_notes = row['delivery_notes'] or ""
        po_notes = row['post_outing_notes'] or ""
        
        updated_game_notes.append({
            "date": row["date"],
            "opponent": row["opponent"],
            "subjective_notes": break_sentences(s_notes),
            "feel_notes": break_sentences(f_notes),
            "mental_notes": break_sentences(m_notes),
            "delivery_notes": break_sentences(d_notes),
            "post_outing_notes": break_sentences(po_notes),
            "id": row['id'],
            })
    return jsonify([dict(row) for row in updated_game_notes])

@app.route("/api/getInsznThrowingPlan", methods = ["POST"])
def getInsznThrowingPlan():
    date = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    results = cursor.execute("Select * from throwing_plan Where date = ?", (date,)).fetchall()
    if not results: #no plan on that date, bail before rdict is referenced below
        conn.close()
        return jsonify({"error": "No throwing plan found for that date"}), 404

    for x in results: #converts sqlite objects into dictionary, since its only one "row" returned dont need to do it like drills where there is multiple
        rdict = dict(x) #just have to add the one row to dict
        rdict["sessions_html"] = break_sentences(rdict.get("throwing_sessions"))
        rdict["th_notes_html"] = break_sentences(rdict.get("throwing_notes"))
        rdict["p_notes_html"] = break_sentences(rdict.get("pitching_notes"))
        rdict["m_notes_html"] = break_sentences(rdict.get("mental_notes"))
        rdict["d_notes_html"] = break_sentences(rdict.get("drill_notes"))
        rdict["pt_notes_html"] = break_sentences(rdict.get("prethrow_notes"))
        rdict["has_days"] = False
        for key, _ in THROWING_PLAN_DAYS:
            day_text = rdict.get(key) or ""
            rdict[key] = day_text
            rdict[key + "_html"] = break_sentences(day_text) if day_text.strip() else ""
            if day_text.strip():
                rdict["has_days"] = True
        rdict["show_days"] = rdict["has_days"] or not bool((rdict.get("throwing_sessions") or "").strip())

    drills = cursor.execute("Select * from throwing_plan_drills Where sessionId = ?", (rdict["id"],)).fetchall() #gets drills based on id from first query
    pre = cursor.execute("Select * from throwing_plan_prethrow Where sessionID = ?", (rdict["id"],)).fetchall()
    
    plyo_drills, catch_drills = split_throwing_plan_drills(drills)
    drdict = {}
    drdict["drills"] = [dict(row) for row in drills] #gets each individual drill and appends to dict.
    predict = {}
    predict["drills"] = [dict(row) for row in pre]
    
    allData = { #combines into one dict to pass back to javascript
        "tp": rdict,
        "drills": drdict,
        "plyo_drills": plyo_drills,
        "catch_drills": catch_drills,
        "prethrow": predict
        }
    conn.close()
    
    return jsonify(allData)

@app.route("/api/getThrowingDay", methods = ["POST"])
def getThrowingDay():
    #the workout input page's throwing days tab swaps days without a page load
    data = request.get_json()
    name = data.get("value")

    result = get_throwing_day_by_name(name)
    if result is None:
        return jsonify({"error": "throwing day not found"}), 404
    return jsonify(result)

#-------WORKOUT DASHBOARD-------------

@app.route("/api/getBodyNotes", methods = ["POST"])
def getBodyNotes():
    #same shape as the throwing notes lookup: the newest N notes on or before the chosen date
    data = request.get_json()
    date = data.get("date")
    time = data.get("time")

    if not date or not time:
        return jsonify({"error": "date and range are both required"}), 400

    return jsonify(get_bodyNotes(date, time))

@app.route("/api/getWorkoutLogNotes", methods = ["POST"])
def getWorkoutLogNotes():
    #the workout log's own notes, same lookup shape as the body notes panel beside it
    data = request.get_json()
    date = data.get("date")
    time = data.get("time")

    if not date or not time:
        return jsonify({"error": "date and range are both required"}), 400

    return jsonify(get_workoutLogNotes(date, time))

@app.route("/api/getSelectedWorkout", methods = ["POST"])
def getSelectedWorkout():
    data = request.get_json()
    table = data.get("type")
    workout = data.get("value")

    #warmups and throwing days keep their own tables and shapes; every other type is a
    #workout_type value. the calendar stores these capitalised, so match case-insensitively
    table = (table or "").strip()
    if table.lower() == "warmup":
        result = get_warmup_by_name(workout)
    elif table.lower() == "throwing":
        #workouts.workout_type excludes Throwing by CHECK, so these are only in throwing_days
        result = get_throwing_day_by_name(workout)
    elif table in WORKOUT_TYPES:
        result = get_workout_by_name(table, workout)
    else:
        return jsonify({"error": "unknown workout type"}), 400

    if result is None:
        return jsonify({"error": "workout not found"}), 404
    return jsonify(result)

@app.route("/api/getWorkoutsByType", methods = ["POST"])
def getWorkoutsByType():
    #the dashboard's one workout tab switches type without a page load, so it needs that
    #type's name list. the workout itself is not sent: it takes a type and a name together
    #to identify one, and the panel shows nothing until both have been picked
    data = request.get_json()
    workout_type = data.get("type")

    if workout_type not in WORKOUT_TYPES:
        return jsonify({"error": "unknown workout type"}), 400

    return jsonify({
        "names": [row["workout_name"] for row in get_workout_names(workout_type)],
    })

#----------PLAYER GOALS------------
@app.route("/api/addPlayerGoals", methods = ["POST"])
def addPlayerGoals():
    data = request.get_json()
    goals = {
        "date": data.get('date'),
        "plan_type": data.get('plan_type'),
        "pitching": data.get('pitching'),
        "arsenal": data.get('arsenal'),
        "delivery": data.get('delivery'),
        "execution": data.get('execution'),
        "gym": data.get('gym'),
        "back": data.get('back'),
        "nutrition": data.get('nutrition'),
        }
    goals = {key: None if value == "" else value for key, value in goals.items()}

    try:
        PlayerGoalsModel(**goals)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO player_goals (date, plan_type, pitching, arsenal, delivery, execution, gym, back, nutrition) VALUES (?,?,?,?,?,?,?,?,?)",
                   (goals["date"], goals["plan_type"], goals["pitching"], goals["arsenal"], goals["delivery"], goals["execution"], goals["gym"], goals["back"], goals["nutrition"]))
    conn.commit()
    conn.close()

    return jsonify({"status": "goals saved"}), 200

@app.route("/api/getPlayerGoals", methods = ["POST"])
def getPlayerGoals():
    data = request.get_json()
    plan_type = data.get('plan_type')
    date = data.get('date')

    #each dashboard asks for its own kind of goals
    result = get_player_goals(plan_type, date)

    if result is None:
        return jsonify({"error": "No goals found"}), 404

    return jsonify(result)

#── workout weight log ───────────────────────────────────────────────────
#a log belongs to one scheduled workout, so daily_workout_id is the key throughout

def _clean_weight_rows(exercises):
    #the modal's completed checkbox is the mark for saving: a row sent with completed false
    #is never stored, and one sent with completed true is stored even with no numbers typed.
    #a row sent without the flag at all falls back to the older rule, where an untouched
    #placeholder row carries nothing and so must not become a stored row.
    cleaned = []
    for ex in exercises or []:
        row = {key: (None if value == "" else value) for key, value in ex.items()}
        if "completed" in row:
            if row.pop("completed") is not True:
                continue
        elif row.get("sets_reps_done") is None and row.get("weight_value") is None and row.get("weight_note") is None:
            continue
        cleaned.append(row)
    return cleaned

@app.route("/api/saveWeightLog", methods = ["POST"])
def saveWeightLog():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "no json body"}), 400

    exercises = data.get("exercises")
    if exercises is not None and not isinstance(exercises, list):
        return jsonify({"error": "exercises must be a list"}), 400
    #nothing downstream coerces these, and _clean_weight_rows assumes a mapping
    for ex in exercises or []:
        if not isinstance(ex, dict):
            return jsonify({"error": "each exercise must be an object"}), 400

    payload = {
        "daily_workout_id": data.get("daily_workout_id"),
        "date_completed": data.get("date_completed"),
        "workout_name": data.get("workout_name"),
        "workout_type": data.get("workout_type"),
        "exercises": _clean_weight_rows(data.get("exercises")),
        }

    try:
        validated = WeightLogModel(**payload)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    #an all-blank save must not create a record. checked after validation so a payload that
    #is both blank and malformed reports the real error rather than this one
    if not validated.exercises:
        return jsonify({"error": "complete one exercise before submission"}), 400

    #a stale id (the calendar row was edited or deleted while the modal was open) would
    #otherwise hit the FK constraint inside save_weight_log and surface as a 500
    conn = get_db_connection()
    scheduled = conn.execute("select 1 from training_calendar_daily_wkouts where ID = ?",
                             (validated.daily_workout_id,)).fetchone()
    conn.close()
    if scheduled is None:
        return jsonify({"error": "that scheduled workout no longer exists"}), 404

    log_id = save_weight_log(
        validated.daily_workout_id,
        {"date_completed": validated.date_completed.isoformat(),
         "workout_name": validated.workout_name,
         "workout_type": validated.workout_type},
        [ex.model_dump() for ex in validated.exercises])

    return jsonify({"status": "log saved", "id": log_id}), 200

def _blank_row(ex_block=None, ex_name=None, sets_reps_rx=None, ex_notes_rx=None):
    return {"ex_block": ex_block, "ex_name": ex_name, "sets_reps_rx": sets_reps_rx,
            "ex_notes_rx": ex_notes_rx,
            "sets_reps_done": None, "weight_value": None, "weight_note": None,
            "placeholder": None, "completed": False}

@app.route("/api/getWeightLog", methods = ["POST"])
def getWeightLog():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "no json body"}), 400

    daily_workout_id = data.get("daily_workout_id")
    date = data.get("date")
    workout_type = data.get("workout_type")
    workout_name = data.get("workout_name")

    if not is_int(daily_workout_id):
        return jsonify({"error": "daily_workout_id must be an integer"}), 400

    #an existing log wins outright: this is that workout's log, opened for editing
    logged = get_weight_log(daily_workout_id)
    if logged:
        stored = []
        for ex in logged["exercises"]:
            row = dict(ex)
            row["placeholder"] = None
            #being in the log is what completed means, so a stored row reopens checked
            row["completed"] = True
            #filled in below for the rows the definition still accounts for
            row["ex_notes_rx"] = None
            stored.append(row)

        #_clean_weight_rows drops anything left blank, so a mid-session save only stores
        #what was filled in. re-merge the rest of the definition back in on reopen, in the
        #definition's own order, or those exercises (and their sets_reps_rx) look like they
        #were never part of the workout
        definition = get_workout_by_name(workout_type, workout_name) if workout_type in WORKOUT_TYPES else None
        if definition and definition.get("exercises"):
            #same positional bucketing as the placeholder path below: repeats pair by
            #occurrence, not just by name, so interleaved names cannot mis-pair
            by_name = {}
            for ex in stored:
                by_name.setdefault(ex["ex_name"], []).append(ex)

            used = {}
            matched = set()
            exercises = []
            for ex in definition["exercises"]:
                name = ex["ex_name"]
                match = None
                #a nameless definition exercise has nothing reliable to match against,
                #so it is always treated as missing rather than risk pairing it with an
                #unrelated nameless stored row
                if name:
                    index = used.get(name, 0)
                    used[name] = index + 1
                    candidates = by_name.get(name, [])
                    if index < len(candidates):
                        match = candidates[index]
                if match is not None:
                    #the prescription rides along with the stored row, so a note cleared
                    #on a previous save is offered again exactly as the sets/reps is
                    match["ex_notes_rx"] = ex["ex_notes_raw"]
                    exercises.append(match)
                    matched.add(id(match))
                else:
                    exercises.append(_blank_row(ex["ex_block"], ex["ex_name"], ex["sets_reps"],
                                                ex["ex_notes_raw"]))

            #a row the current definition no longer accounts for (added by hand, or the
            #definition changed since this was logged) must still not be dropped
            exercises.extend(ex for ex in stored if id(ex) not in matched)
        else:
            exercises = stored

        #the workout's own notes are a cue to read while logging, the same as the
        #prescribed sets/reps and exercise notes. blank when the calendar's free-text
        #name matched no definition
        return jsonify({"logged": True, "prefilled_from": None, "exercises": exercises,
                        "notes": definition["notes"] if definition else ""}), 200

    #otherwise the rows come from the workout definition. the calendar stores the name as
    #free text with nothing constraining it, so this can legitimately find nothing
    definition = get_workout_by_name(workout_type, workout_name) if workout_type in WORKOUT_TYPES else None
    if definition and definition.get("exercises"):
        exercises = [_blank_row(ex["ex_block"], ex["ex_name"], ex["sets_reps"], ex["ex_notes_raw"])
                     for ex in definition["exercises"]]
    else:
        exercises = [_blank_row()]

    #last time's numbers are offered as placeholders, never as values
    previous = get_previous_weight_log(workout_name, date) if workout_name and date else None
    if previous:
        #matched by name, but repeats pair positionally: a workout can log the same exercise
        #twice (a warm-up set then a working set), and a flat name->row map would hand both
        #of today's rows the last one's numbers and silently lose the first
        by_name = {}
        for ex in previous["exercises"]:
            by_name.setdefault(ex["ex_name"], []).append(ex)

        used = {}
        for row in exercises:
            name = row["ex_name"]
            #a nameless row (the no-definition fallback) has nothing to match on
            if not name:
                continue
            matches = by_name.get(name)
            if not matches:
                continue
            index = used.get(name, 0)
            used[name] = index + 1
            if index < len(matches):
                match = matches[index]
                row["placeholder"] = {"sets_reps_done": match["sets_reps_done"],
                                      "weight_value": match["weight_value"],
                                      "weight_note": match["weight_note"]}

    return jsonify({"logged": False,
                    "prefilled_from": previous["date_completed"] if previous else None,
                    "exercises": exercises,
                    "notes": definition["notes"] if definition else ""}), 200

#── workout dashboard notes ──────────────────────────────────────────────
#same shape as the goals pair above: every save is a new dated row, so the
#dropdown keeps a history rather than the panel overwriting itself

@app.route("/api/addWorkoutNotes", methods = ["POST"])
def addWorkoutNotes():
    data = request.get_json()
    note = {
        "date": data.get('date'),
        "notes": data.get('notes'),
        }
    note = {key: None if value == "" else value for key, value in note.items()}

    try:
        WorkoutNotesModel(**note)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO workout_notes (date, notes) VALUES (?,?)",
                   (note["date"], note["notes"]))
    conn.commit()
    conn.close()

    return jsonify({"status": "notes saved"}), 200

@app.route("/api/getWorkoutNotes", methods = ["POST"])
def getWorkoutNotes():
    data = request.get_json()
    date = data.get('date')

    result = get_workout_notes(date)

    if result is None:
        return jsonify({"error": "No notes found"}), 404

    return jsonify(result)


@app.route("/api/addWeeklyTargets", methods = ["POST"])
def addWeeklyTargets():
    data = request.get_json(silent=True) or {}
    targets = {
        "date": None if data.get("date") == "" else data.get("date"),
        "lift": 0 if data.get("lift") in (None, "") else data.get("lift"),
        "armcare": 0 if data.get("armcare") in (None, "") else data.get("armcare"),
        "back": 0 if data.get("back") in (None, "") else data.get("back"),
        "conditioning": 0 if data.get("conditioning") in (None, "") else data.get("conditioning"),
    }

    try:
        validated = WeeklyTargetsModel(**targets)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO weekly_targets (date, lift, armcare, back, conditioning) VALUES (?,?,?,?,?)",
        (validated.date.isoformat(), validated.lift, validated.armcare, validated.back, validated.conditioning),
    )
    conn.commit()
    conn.close()

    return jsonify({"status": "targets saved"}), 200


@app.route("/api/getWeeklyTargets", methods = ["POST"])
def getWeeklyTargets():
    data = request.get_json(silent=True) or {}
    ref_date = data.get("week_start") or data.get("date")

    if not ref_date:
        return jsonify({"error": "week_start is required"}), 400

    try:
        result = get_weekly_targets(ref_date)
    except ValueError:
        return jsonify({"error": "date must be YYYY-MM-DD"}), 400

    return jsonify(result), 200



#── editing saved workouts, warmups and throwing days ────────────────────

@app.route("/api/getRecordForEdit", methods = ["POST"])
def getRecordForEdit():
    data = request.get_json()
    record_type = data.get("record_type")
    record_id = data.get("id")

    if not record_id:
        return jsonify({"error": "record id is required"}), 400

    if record_type == "workout":
        result = get_workout_for_edit(record_id)
    elif record_type == "warmup":
        result = get_warmup_for_edit(record_id)
    elif record_type == "throwing_day":
        result = get_throwing_day_for_edit(record_id)
    else:
        return jsonify({"error": "unknown record type"}), 400

    if result is None:
        return jsonify({"error": "record not found"}), 404
    return jsonify(result)

@app.route("/api/updateWorkout", methods = ["POST"])
def updateWorkout():
    data = request.get_json()
    workout = {
        "id": data.get("id"),
        "date": data.get("date"),
        "workout_type": data.get("workout_type"),
        "workout_name": data.get("workout_name"),
        "notes": data.get("notes"),
        "exercises": data.get("exercises") or [],
        }
    try:
        UpdateWorkoutModel(**workout)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    #skip rows the user emptied out rather than removed
    exercises = [blank_to_none(x) for x in workout["exercises"] if any(x.values())]
    if not update_workout(workout["id"], blank_to_none({key: workout[key] for key in ("date", "workout_type", "workout_name", "notes")}), exercises):
        return jsonify({"error": "No row updated"}), 404

    return jsonify({"status": "update complete"}), 200

@app.route("/api/updateWarmup", methods = ["POST"])
def updateWarmup():
    data = request.get_json()
    warmup = {
        "id": data.get("id"),
        "date": data.get("date"),
        "name": data.get("name"),
        "rollout_ex": data.get("rollout_ex"),
        "spine_ex": data.get("spine_ex"),
        "hip_ex": data.get("hip_ex"),
        "shoulder_ex": data.get("shoulder_ex"),
        "arm_ex": data.get("arm_ex"),
        "dynamic_ex": data.get("dynamic_ex"),
        "notes": data.get("notes"),
        }
    try:
        UpdateWarmupModel(**warmup)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    fields = blank_to_none({key: value for key, value in warmup.items() if key != "id"})
    if not update_warmup(warmup["id"], fields):
        return jsonify({"error": "No row updated"}), 404

    return jsonify({"status": "update complete"}), 200

@app.route("/api/updateThrowingDay", methods = ["POST"])
def updateThrowingDay():
    data = request.get_json()
    day = {
        "id": data.get("id"),
        "date": data.get("date"),
        "day_name": data.get("day_name"),
        "session_type": data.get("session_type"),
        "notes": data.get("notes"),
        "plyo_drills": data.get("plyo_drills") or [],
        "throwing_drills": data.get("throwing_drills") or [],
        }
    try:
        UpdateThrowingDayModel(**day)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    drills_by_type = { #skip rows the user emptied out rather than removed
        "plyo": [blank_to_none(x) for x in day["plyo_drills"] if any(x.values())],
        "throwing": [blank_to_none(x) for x in day["throwing_drills"] if any(x.values())],
        }
    if not update_throwing_day(day["id"], blank_to_none({key: day[key] for key in ("date", "day_name", "session_type", "notes")}), drills_by_type):
        return jsonify({"error": "No row updated"}), 404

    return jsonify({"status": "update complete"}), 200

@app.route("/api/createWorkout", methods = ["POST"])
def createWorkout():
    #an edit modal that started from a prior workout saves here. the payload is the same
    #as updateWorkout minus the id, so the record the modal was opened from is untouched
    data = request.get_json()
    workout = {
        "date": data.get("date"),
        "workout_type": data.get("workout_type"),
        "workout_name": data.get("workout_name"),
        "notes": data.get("notes"),
        "exercises": data.get("exercises") or [],
        }
    try:
        NewWorkoutModel(**workout)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    #skip rows the user emptied out rather than removed
    exercises = [blank_to_none(x) for x in workout["exercises"] if any(x.values())]
    workout_id = create_workout(
        blank_to_none({key: workout[key] for key in ("date", "workout_type", "workout_name", "notes")}),
        exercises)

    return jsonify({"status": "create complete", "id": workout_id}), 200

@app.route("/api/createWarmup", methods = ["POST"])
def createWarmup():
    data = request.get_json()
    warmup = {
        "date": data.get("date"),
        "name": data.get("name"),
        "rollout_ex": data.get("rollout_ex"),
        "spine_ex": data.get("spine_ex"),
        "hip_ex": data.get("hip_ex"),
        "shoulder_ex": data.get("shoulder_ex"),
        "arm_ex": data.get("arm_ex"),
        "dynamic_ex": data.get("dynamic_ex"),
        "notes": data.get("notes"),
        }
    try:
        NewWarmupModel(**warmup)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    warmup_id = create_warmup(blank_to_none(warmup))

    return jsonify({"status": "create complete", "id": warmup_id}), 200

@app.route("/api/createThrowingDay", methods = ["POST"])
def createThrowingDay():
    data = request.get_json()
    day = {
        "date": data.get("date"),
        "day_name": data.get("day_name"),
        "session_type": data.get("session_type"),
        "notes": data.get("notes"),
        "plyo_drills": data.get("plyo_drills") or [],
        "throwing_drills": data.get("throwing_drills") or [],
        }
    try:
        NewThrowingDayModel(**day)
    except ValidationError as e:
        return jsonify(e.errors()), 400

    drills_by_type = { #skip rows the user emptied out rather than removed
        "plyo": [blank_to_none(x) for x in day["plyo_drills"] if any(x.values())],
        "throwing": [blank_to_none(x) for x in day["throwing_drills"] if any(x.values())],
        }
    day_id = create_throwing_day(
        blank_to_none({key: day[key] for key in ("date", "day_name", "session_type", "notes")}),
        drills_by_type)

    return jsonify({"status": "create complete", "id": day_id}), 200

@app.route("/api/deleteRecord", methods = ["POST"])
def deleteRecord():
    data = request.get_json()
    record_type = data.get("record_type")
    record_id = data.get("id")

    if not record_id:
        return jsonify({"error": "record id is required"}), 400

    if record_type == "workout":
        deleted = delete_workout(record_id)
    elif record_type == "warmup":
        deleted = delete_warmup(record_id)
    elif record_type == "throwing_day":
        deleted = delete_throwing_day(record_id)
    else:
        return jsonify({"error": "unknown record type"}), 400

    if not deleted:
        return jsonify({"error": "No row deleted"}), 404
    return jsonify({"status": "delete complete"}), 200


#TRAINING CALENDAR ROUTES

#both calendar write routes answer with the full day rather than the rows they touched,
#so the client can replace that date outright instead of merging. aliased to the keys
#the calendar renders from; completed is 0/1 and reads as a boolean on the JS side.
#bools are ints in python, so isinstance alone lets True through as 1 — every id,
#month and year off the wire goes through this instead
def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)

def calendar_day(cursor, session_id):
    rows = cursor.execute("""SELECT w.ID AS id, c.workout_date AS date,
                                    w.workout_type AS type, w.workout_name AS name,
                                    w.completed AS done,
                                    (l.id IS NOT NULL) AS logged
                             FROM training_calendar_daily_wkouts w
                             JOIN training_calendar c ON c.ID = w.session_id
                             LEFT JOIN workout_weight_log l ON l.daily_workout_id = w.ID
                             WHERE w.session_id = ?
                             ORDER BY """ + CALENDAR_ORDER_BY, (session_id,)).fetchall()
    return [dict(row) for row in rows]

@app.route("/api/getWorkoutNamesByType", methods = ["POST"])
def get_workout_names_by_type():
    data = request.get_json()
    workout_type = data.get("type")
    
    if workout_type not in WORKOUT_TYPES:
        return jsonify({"error": "unknown workout type"}), 400
    
    if workout_type == "Throwing":
        names = get_throwing_workouts_by_name()
    elif workout_type == "Warmup":
        names = get_warmup_names()
    else:
        names = get_workout_names(workout_type)
    
    if names is None:
        return jsonify({"error": "workout names not found"}), 404
    
    return jsonify([dict(row) for row in names])

@app.route("/api/addWorkouttoCalendar", methods = ["POST"])
def addWorkouttoCalendar():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "no json body"}), 400
    
    date = data.get("date")
    workouts = data.get("workouts")
    
    #workout_date is UNIQUE and compares as a string, so an unpadded or differently
    #formatted date would open a second session row for a day that already has one
    #strptime accepts unpadded numbers, so re-emit the parsed date rather than trusting
    #the string that came in: '2026-9-11' and '2026-09-11' must not become two rows
    try:
        date = datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return jsonify({"error": "date must be YYYY-MM-DD"}), 400
    
    #an empty list would commit a session header with nothing under it
    if not isinstance(workouts, list) or not workouts:
        return jsonify({"error": "at least one workout is required"}), 400
    
    #nothing on training_calendar_daily_wkouts constrains these, and the calendar
    #builds its chip colours off workout_type, so the check has to happen here
    for row in workouts:
        if not isinstance(row, dict):
            return jsonify({"error": "each workout must be an object"}), 400
        if row.get("type") not in WORKOUT_TYPES:
            return jsonify({"error": "unknown workout type"}), 400
        if not str(row.get("name") or "").strip():
            return jsonify({"error": "workout name is required"}), 400
    
    conn = get_db_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()
    
    try:
        #if date already exists, dont insert, return id of date already in there, returns id of inserted one if its new.
        session_id = cursor.execute("INSERT INTO training_calendar (workout_date) VALUES (?) ON CONFLICT(workout_date) DO UPDATE SET workout_date = excluded.workout_date RETURNING ID", (date,)).fetchone()
        for row in workouts:
            cursor.execute("INSERT into training_calendar_daily_wkouts (session_id, workout_type, workout_name) VALUES (?,?,?)", 
                       (session_id["ID"], row["type"], row["name"]))
        
        saved = calendar_day(cursor, session_id["ID"])
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 404
    
    conn.commit()
    conn.close()
    
    return jsonify({"status": "update complete", "workouts": saved}), 200

@app.route("/api/updateCalendarWorkouts", methods = ["POST"])
def updateCalendarWorkouts():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "no json body"}), 400
    
    date = data.get("date")
    workouts = data.get("workouts")
    deleted = data.get("deleted")
    moved = data.get("moved")
    move_to = data.get("move_to")
    
    try:
        date = datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return jsonify({"error": "date must be YYYY-MM-DD"}), 400
    
    if workouts is None:
        workouts = []
    if deleted is None:
        deleted = []
    if moved is None:
        moved = []
    if not isinstance(workouts, list) or not isinstance(deleted, list) or not isinstance(moved, list):
        return jsonify({"error": "workouts, deleted and moved must be lists"}), 400
    
    #ids arrive from the browser, so nothing guarantees they are integers or that they
    #belong to this date. every statement below is scoped by session_id for that reason.
    completed_ids = []
    cleared_ids = []
    for row in workouts:
        if not isinstance(row, dict) or not is_int(row.get("id")):
            return jsonify({"error": "each workout needs an integer id"}), 400
        if row.get("done"):
            completed_ids.append(row["id"])
        else:
            cleared_ids.append(row["id"])
    
    for workout_id in deleted:
        if not is_int(workout_id):
            return jsonify({"error": "deleted must be a list of integer ids"}), 400

    for workout_id in moved:
        if not is_int(workout_id):
            return jsonify({"error": "moved must be a list of integer ids"}), 400

    if moved:
        try:
            move_to = datetime.strptime(move_to, "%Y-%m-%d").strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return jsonify({"error": "move_to must be YYYY-MM-DD"}), 400
    else:
        move_to = None
    
    conn = get_db_connection()
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()
    
    try:
        session = cursor.execute("Select ID from training_calendar WHERE workout_date = ?", (date,)).fetchone()
        if session is None:
            conn.close()
            return jsonify({"error": "no workouts logged for that date"}), 404
        session_id = session["ID"]
        
        #delete first: a row marked for deletion should not also have its flag written
        for workout_id in deleted:
            cursor.execute("DELETE from training_calendar_daily_wkouts WHERE ID = ? AND session_id = ?",
                           (workout_id, session_id))
        
        moved_workouts = None
        if moved and move_to != date:
            target_session = cursor.execute(
                "INSERT INTO training_calendar (workout_date) VALUES (?) ON CONFLICT(workout_date) DO UPDATE SET workout_date = excluded.workout_date RETURNING ID",
                (move_to,)).fetchone()
            target_session_id = target_session["ID"]
            for workout_id in moved:
                if workout_id in deleted:
                    continue
                cursor.execute("UPDATE training_calendar_daily_wkouts SET session_id = ? WHERE ID = ? AND session_id = ?",
                               (target_session_id, workout_id, session_id))
                if cursor.rowcount > 0:
                    cursor.execute("UPDATE workout_weight_log SET date_completed = ? WHERE daily_workout_id = ?",
                                   (move_to, workout_id))
        
        for flag, ids in ((1, completed_ids), (0, cleared_ids)):
            for workout_id in ids:
                if workout_id in deleted:
                    continue
                if move_to and move_to != date and workout_id in moved:
                    cursor.execute("UPDATE training_calendar_daily_wkouts SET completed = ? WHERE ID = ? AND session_id = ?",
                                   (flag, workout_id, target_session_id))
                else:
                    cursor.execute("UPDATE training_calendar_daily_wkouts SET completed = ? WHERE ID = ? AND session_id = ?",
                                   (flag, workout_id, session_id))
        
        if moved and move_to != date:
            moved_workouts = calendar_day(cursor, target_session_id)
        
        saved = calendar_day(cursor, session_id)
        if moved and move_to == date:
            moved_workouts = saved
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 400
    
    conn.commit()
    conn.close()
    
    response = {"status": "update complete", "workouts": saved}
    if moved:
        response["moved_to"] = move_to
        response["moved_workouts"] = moved_workouts
    return jsonify(response), 200
