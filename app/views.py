# -*- coding: utf-8 -*-
from app import app
from app.models import inszn_dash_data, get_inszn_throwing_plan_dates, get_game_notes, get_throwing_notes, get_last_throwing_note, get_throwing_plan, get_throwing_plan_prethrow, get_last7d_throw_breakdown
from app.models import get_totalthrows4wk, get_adjustedthrows4wk, get_throwing_notes_dates, get_bullpen_report_files, get_outing_report_files, get_throwing_day_types
from app.models import get_RatingsAvgs, get_bodyNotes_dates, get_bodyNotes, get_workoutLogNotes, get_workoutLogNotes_dates, get_warmup_names
from app.models import WORKOUT_TYPES, THROWING_SESSION_TYPES, THROWING_BALL_WEIGHTS, IMPLEMENT_TYPES, THROW_TYPES
from app.models import get_player_goals, get_player_goals_dates, get_workout_notes, get_workout_notes_dates
from app.models import get_weekly_targets, get_weekly_targets_weeks
from app.models import get_throwing_day_names, getCalendarWorkouts, get_journal_entry_dates
from flask import render_template, redirect, url_for


@app.route("/", methods=["GET"])
def index():
    return redirect(url_for('inszn_home'))

@app.route('/bullpen-report', methods = ["GET", "POST"])
def bullpen_report():
    filenames = get_bullpen_report_files()
    return render_template('bullpen_report.html', filenames=filenames)

@app.route('/inszn-home', methods = ["GET", "POST"])
def inszn_home():
    throwing_notes = get_throwing_notes()  
    last_throwing_note = get_last_throwing_note()
    throwing_plan, plyo_drills, catch_drills = get_throwing_plan()
    tp_prethrow = get_throwing_plan_prethrow()
    plan_dates = get_inszn_throwing_plan_dates()
    notes_dates = get_throwing_notes_dates()
    throwing_days = get_throwing_day_types()
    peak_velo, avg_readiness, acr, prev_throw_day, days_last_game, avg_velos = inszn_dash_data()
    throws4wk = get_totalthrows4wk()
    adjustedthrows4wk = get_adjustedthrows4wk()
    game_notes, game_dates = get_game_notes()
    player_goals = get_player_goals('pitching')
    player_goals_dates = get_player_goals_dates('pitching')
    throws_breakdown = get_last7d_throw_breakdown()

    tableID = None
    for x in throwing_plan: #get id of throwing plan
        tableID = x['id']

    return render_template('inszn_home.html',throwing_notes = throwing_notes, throwing_plan=throwing_plan,
                           plyo_drills=plyo_drills, catch_drills=catch_drills, tp_prethrow = tp_prethrow,
                           tableID = tableID, plan_dates = plan_dates, notes_dates = notes_dates, throwing_days = throwing_days,
                           peak_velo = peak_velo, avg_readiness = avg_readiness, acr = acr, throws_breakdown = throws_breakdown,
                           prev_throw_day = prev_throw_day, days_last_game = days_last_game, throws4wk = throws4wk, adjustedthrows4wk = adjustedthrows4wk, avg_velos = avg_velos,
                           game_notes = game_notes, game_dates = game_dates, player_goals = player_goals, player_goals_dates = player_goals_dates,
                           last_throwing_note = last_throwing_note)

@app.route('/inszn_throwing_form', methods=["GET", "POST"])
def inszn_throwing_form():
    return render_template('inszn_throwing_form.html', session_types = THROWING_SESSION_TYPES,
                           ball_weights = THROWING_BALL_WEIGHTS, implement_types = IMPLEMENT_TYPES,
                           throw_types = THROW_TYPES)

@app.route('/game_form', methods=["GET", "POST"])
def game_form():
    return render_template('game_form.html')

@app.route('/outing_report', methods=["GET", "POST"])
def outing_report():
    filenames = get_outing_report_files()
    return render_template('outing_report.html', filenames=filenames)

@app.route('/inszn_throwing_plan', methods=["GET", "POST"])
def inszn_throwing_plan():
    plan_dates = get_inszn_throwing_plan_dates()
    return render_template('inszn_throwing_plan.html', plan_dates=plan_dates)

@app.route('/game_data_dashboard', methods=["GET", "POST"])
def game_data_dashboard():
    return render_template('game_data_dashboard.html')

@app.route('/workout_dashboard', methods=["GET", "POST"])
def workout_dashboard():
    energy, fatigue, motivation, focus = get_RatingsAvgs()
    dates = get_bodyNotes_dates()
    body_notes = get_bodyNotes()
    wkout_notes_log_dates = get_workoutLogNotes_dates()
    wkout_notes_log = get_workoutLogNotes()
    player_goals = get_player_goals('workout')
    player_goals_dates = get_player_goals_dates('workout')
    workout_notes = get_workout_notes()
    workout_notes_dates = get_workout_notes_dates()
    weekly_targets = get_weekly_targets()
    weekly_targets_weeks = get_weekly_targets_weeks()

    return render_template('workout_dashboard.html', energy = energy, fatigue = fatigue, motivation = motivation, focus = focus,
                          dates = dates, body_notes = body_notes,
                          player_goals = player_goals, player_goals_dates = player_goals_dates,
                          workout_notes = workout_notes, workout_notes_dates = workout_notes_dates,
                          weekly_targets = weekly_targets, weekly_targets_weeks = weekly_targets_weeks,
                          wkout_notes_log = wkout_notes_log, wkout_notes_log_dates = wkout_notes_log_dates)

#nothing behind it yet: the page is a placeholder until there is workout data to chart
@app.route('/workout_data', methods=["GET"])
def workout_data():
    return render_template('workout_data.html')

@app.route('/workout_form', methods=["GET", "POST"])
def workout_form():
    return render_template('workout_form.html')

@app.route('/lifting_forms', methods=["GET", "POST"])
def lifting_forms():
    #only the dropdowns' options: every view panel opens on a blank placeholder, so a table
    #built here would show a record no dropdown claims - the latest warmup or throwing day,
    #or the first type's workout. the JS fills each table once something is actually picked
    warmup_names = get_warmup_names()
    throwing_day_names = get_throwing_day_names()
    return render_template('lifting_forms.html', workout_types = WORKOUT_TYPES,
                           session_types = THROWING_SESSION_TYPES, ball_weights = THROWING_BALL_WEIGHTS,
                           warmup_names = warmup_names, throwing_day_names = throwing_day_names)

@app.route('/training_calendar', methods=["GET", "POST"])
def training_calendar():
    workouts = getCalendarWorkouts()
    #the days already logged in either journal, so the side panel's links can strike themselves out
    journal_dates = get_journal_entry_dates()
    return render_template('training_calendar.html', workout_types = WORKOUT_TYPES, workouts = workouts,
                           journal_dates = journal_dates)
