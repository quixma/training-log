//once html is loaded, get inital chart
document.addEventListener("DOMContentLoaded", () => {
    initializeChart();
    initializeThrowsBreakdownChart();
    syncCurrentPlanDay();

    //rotating the phone crosses the breakpoint, and Chart.js merges its defaults in at
    //construction, so both charts are rebuilt rather than handed a fresh options object
    PitchCharts.onWidthChange(() => {
        if (typeof throwsBreakdownChart !== 'undefined' && throwsBreakdownChart) {
            throwsBreakdownChart.destroy();
        }
        initializeThrowsBreakdownChart();
        rebuildMetricChart();
    });
});

//get form elements for chart values
const metricSelect = document.getElementById('metric-select')
const timeframeSelect = document.getElementById('time-select')

//get drill row for drill notes
// const drill_row = document.getElementById("drill-row");

//the weekly plan header buttons
var editTP_Btn = document.getElementById('editTP');
var toggleWeekPlan_Btn = document.getElementById('toggleWeekPlan');

//edit throwing plan button/modal
var modalTP = document.getElementById('editTP-modal')
var saveTP_Btn = document.getElementById('saveTP')

//edit throwing notes button/modal
var modalNotes = document.getElementById('editNotes-modal')
var saveNotes_Btn = document.getElementById('saveNotes')

//player goals button/modal
var modalGoals = document.getElementById('editGoals-modal')
var editGoals_Btn = document.getElementById('editGoals')
var saveGoalsBtn = document.getElementById('saveGoals')
var rowPlayerGoals = document.getElementById("goals-data-row");

//throwing plan and notes labels
const throwingPlanSelect = document.getElementById('retrieve-throwing-plan');
const throwingNoteSelect = document.getElementById('retrieve-throwing-notes');
const throwingNoteTimeSelect = document.getElementById('throwing-notes-time');
const throwingDaySelect = document.getElementById('throwing-day-type');
const throwingDayTimeSelect = document.getElementById('throwing-day-time');
const gameNoteSelect = document.getElementById('retrieve-game-notes');
const playerGoalsSelect = document.getElementById('retrieve-player-goals');

//add event listeners
throwingPlanSelect.addEventListener("change", GetThrowingPlan);
throwingNoteSelect.addEventListener("change", GetThrowingNotes);
throwingNoteTimeSelect.addEventListener("change", GetThrowingNotes);
throwingDaySelect.addEventListener("change", GetThrowingNotesByDay);
throwingDayTimeSelect.addEventListener("change", GetThrowingNotesByDay);
gameNoteSelect.addEventListener("change", GetGameNotes);
playerGoalsSelect.addEventListener("change", GetPlayerGoals);

//chart event listeners
metricSelect.addEventListener("change", getData);
timeframeSelect.addEventListener("change", getData);

// Close buttons
document.querySelectorAll('.modal-close').forEach(btn => {
    btn.addEventListener('click', () => {
        document.getElementById(btn.dataset.modal).classList.remove('active');
    });
});
// Click outside to close
document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', e => {
        if (e.target === modal) modal.classList.remove('active');
    });
});

GetThrowingPlan();
GetThrowingNotes();
GetThrowingNotesByDay();
GetGameNotes();
GetPlayerGoals();
getData(); //chart api data


//tab control on home screen
function openTab(evt, tabName) {
    document.querySelectorAll('.tabcontent').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tablinks').forEach(t => t.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
    evt.currentTarget.classList.add('active');
}

function openModal(id) {
    const modal = document.getElementById(id);
    modal.classList.add('active');
    //a modal remembers where it was scrolled last time and restores that offset when it is
    //shown again, which can leave the header out of view; always start at the header
    const inner = modal.querySelector('.modal-inner');
    if (inner) inner.scrollTop = 0;
}

//-------------PLAYER GOALS  FUNCTIONS-------------
async function GetPlayerGoals() {
    date = playerGoalsSelect.value;

    if (!date) {
        console.log("Enter a search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getPlayerGoals',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify({ plan_type: "pitching", date: date })
            });

        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdatePlayerGoalsTable(data);
    }
}
function UpdatePlayerGoalsTable(data) {
    const table = document.getElementById('player_goals_body');
    const row = table.rows[0];

    row.cells[0].innerText = data["date"];
    row.cells[1].innerHTML = data["pitching_html"]; //pre-formatted with <br> by the backend
    row.cells[2].innerHTML = data["arsenal_html"];
    row.cells[3].innerHTML = data["delivery_html"];
    row.cells[4].innerHTML = data["execution_html"];
    //keep the raw copies in step, so the modal prefills with what was typed
    row.dataset.pitching = data["pitching"];
    row.dataset.arsenal = data["arsenal"];
    row.dataset.delivery = data["delivery"];
    row.dataset.execution = data["execution"];
}

editGoals_Btn.onclick = function () { //log new player plan goals
    openModal('editGoals-modal');

    //default date to today, clear prior entries so a new dated entry is created
    document.getElementById("goals-date").value = new Date().toISOString().split('T')[0];
    //the raw copies, not the cells: reading the rendered <br> text back would inject
    //newlines into the textarea and compound them on every save
    document.getElementById("goals-pitching").value = rowPlayerGoals.dataset.pitching || "";
    document.getElementById("goals-arsenal").value = rowPlayerGoals.dataset.arsenal || "";
    document.getElementById("goals-delivery").value = rowPlayerGoals.dataset.delivery || "";
    document.getElementById("goals-execution").value = rowPlayerGoals.dataset.execution || "";
}

saveGoalsBtn.onclick = function () {
    const newGoals = {
        date: document.getElementById("goals-date").value,
        plan_type: "pitching", //this dashboard owns the pitching goals; workout goals have their own page
        pitching: document.getElementById("goals-pitching").value,
        arsenal: document.getElementById("goals-arsenal").value,
        delivery: document.getElementById("goals-delivery").value,
        execution: document.getElementById("goals-execution").value
    }

    fetch('/api/addPlayerGoals',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify(newGoals)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Save success:', data);
            modalGoals.style.display = "none";
            window.location.reload();
        })
        .catch(error => {
            console.error('Save failed:', error);
            alert('Save failed. See console.');
        });
}

//-------------THROWING PLAN FUNCTIONS-------------
//keys match the throwing_plan columns / form field names, in Monday-to-Sunday order
const THROWING_PLAN_DAYS = [
    { key: 'monday', label: 'Monday' },
    { key: 'tuesday', label: 'Tuesday' },
    { key: 'wednesday', label: 'Wednesday' },
    { key: 'thursday', label: 'Thursday' },
    { key: 'friday', label: 'Friday' },
    { key: 'saturday', label: 'Saturday' },
    { key: 'sunday', label: 'Sunday' },
];

//the plan opens on whatever weekday today is, regardless of the plan's own date,
//so a week written ahead of time still lands on today's session
function currentDayKey() {
    return ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'][new Date().getDay()];
}

//the server marks today when the page is built; re-mark it with the browser's date so a
//timezone gap between server and viewer cannot open the plan on the wrong day
function syncCurrentPlanDay() {
    const today = currentDayKey();
    document.querySelectorAll('#throwing_plan_body .week-plan-day').forEach(day => {
        day.classList.toggle('is-today', day.dataset.day === today);
    });
}

function planHasDays(tp) {
    return THROWING_PLAN_DAYS.some(day => (tp[day.key] || "").trim());
}

//legacy fallback applies only when no day has text AND throwing_sessions actually has text;
//a brand-new plan saved with blank days still shows today's placeholder and toggle
function planShowsDays(tp) {
    return planHasDays(tp) || !(tp["throwing_sessions"] || "").trim();
}

//one labelled line per day, falling back to the old single text block for older plans
function weeklyPlanHtml(tp) {
    if (!planShowsDays(tp)) {
        return `<div class="week-plan-day-text">${tp["sessions_html"] || tp["throwing_sessions"] || ""}</div>`;
    }
    const today = currentDayKey();
    return THROWING_PLAN_DAYS.map(day => {
        const hasText = Boolean((tp[day.key] || "").trim());
        const text = hasText ? (tp[day.key + "_html"] || "") : "";
        const body = text ? text : '<span class="week-plan-empty">—</span>';
        const todayClass = day.key === today ? ' is-today' : '';
        return `<div class="week-plan-day${todayClass}" data-day="${day.key}">` +
               `<span class="week-plan-day-name">${day.label}</span>` +
               `<div class="week-plan-day-text">${body}</div></div>`;
    }).join("");
}

//the header toggle opens the full week; it collapses again whenever the shown plan changes
//and hides for legacy plans that only have the old single text block
function resetWeekPlanToggle(showToggle) {
    const display = document.querySelector('#throwing_plan_body .week-plan-display');
    if (display) display.classList.remove('show-all');
    if (toggleWeekPlan_Btn) {
        toggleWeekPlan_Btn.hidden = !showToggle;
        toggleWeekPlan_Btn.textContent = 'Show Full Week';
        toggleWeekPlan_Btn.setAttribute('aria-expanded', 'false');
    }
}

if (toggleWeekPlan_Btn) {
    toggleWeekPlan_Btn.addEventListener('click', function () {
        const display = document.querySelector('#throwing_plan_body .week-plan-display');
        if (!display) return;
        const expanded = display.classList.toggle('show-all');
        toggleWeekPlan_Btn.textContent = expanded ? 'Show Today' : 'Show Full Week';
        toggleWeekPlan_Btn.setAttribute('aria-expanded', String(expanded));
    });
}

const TP_DRILL_FIELDS = {
    '.row-drill-name': 'drill_name',
    '.row-ball-weight': 'ball_weight',
    '.row-target-velo': 'target_velo',
    '.row-throw-count': 'throw_count',
    '.row-drill-notes': 'drill_notes',
};

function readTableDrillRows(tbodyId) {
    const tbody = document.getElementById(tbodyId);
    if (!tbody) return [];
    return Array.from(tbody.rows).map(row => ({
        drill_name: (row.cells[0] && row.cells[0].innerText.trim()) || "",
        ball_weight: (row.cells[1] && row.cells[1].innerText.trim()) || "",
        target_velo: (row.cells[2] && row.cells[2].innerText.trim()) || "",
        throw_count: (row.cells[3] && row.cells[3].innerText.trim()) || "",
        drill_notes: row.dataset.notes !== undefined
            ? row.dataset.notes
            : ((row.cells[4] && row.cells[4].innerText.trim()) || ""),
    })).filter(d => d.drill_name || d.ball_weight || d.target_velo || d.throw_count || d.drill_notes);
}

document.getElementById('addTpPlyoRow').onclick = () => addModalRow('edit-tp-plyo-rows', 'tp-drill-row-template');
document.getElementById('removeTpPlyoRow').onclick = () => removeModalRow('edit-tp-plyo-rows');
document.getElementById('addTpCatchRow').onclick = () => addModalRow('edit-tp-catch-rows', 'tp-drill-row-template');
document.getElementById('removeTpCatchRow').onclick = () => removeModalRow('edit-tp-catch-rows');

//updating and displaying throwing plan tab
async function GetThrowingPlan() { //update for pre throw as well.
    date = throwingPlanSelect.value;
    if (!date) {
        console.log("Enter a search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getInsznThrowingPlan',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(date)
            });

        // Check if response is ok before parsing, display to html
        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        tp = data.tp;
        plyo = data.plyo_drills || [];
        catchPlay = data.catch_drills || [];
        pre = data.prethrow;
        UpdateThrowingPlanTable(tp, plyo, catchPlay, pre.drills)
    }
}
function UpdateThrowingPlanTable(tp, plyo, catchPlay, pre) {
    const table = document.getElementById('throwing_plan_body');
    const notesBody = document.getElementById('throwing_plan_notes_body');
    const notesRow = notesBody ? notesBody.rows[0] : null;
    const plyoTable = document.getElementById('plyo_drills_body');
    const catchTable = document.getElementById('catch_drills_body');
    const row = table ? table.rows[0] : null;
    if (!row) return;

    row.setAttribute('id', tp.id); //updates id of throwing plan table row to the currently displayed throwing plan, so if you edit an old one, routes update to correct throwing plan
    if (editTP_Btn) editTP_Btn.hidden = false;

    row.cells[0].innerText = tp["date"];
    row.cells[1].innerHTML = `<div class="week-plan-display">${weeklyPlanHtml(tp)}</div>`;
    resetWeekPlanToggle(planShowsDays(tp));
    //the notes sit in their own card beneath the weekly plan
    if (notesRow) {
        notesRow.cells[0].innerHTML = tp["th_notes_html"] !== undefined ? tp["th_notes_html"] : (tp["throwing_notes"] || "");
        notesRow.cells[1].innerHTML = tp["p_notes_html"] !== undefined ? tp["p_notes_html"] : (tp["pitching_notes"] || "");
        notesRow.cells[2].innerHTML = tp["m_notes_html"] !== undefined ? tp["m_notes_html"] : (tp["mental_notes"] || "");
    }
    row.dataset.sessions = tp["throwing_sessions"] || "";
    THROWING_PLAN_DAYS.forEach(day => { row.dataset[day.key] = tp[day.key] || ""; });
    row.dataset.throwingNotes = tp["throwing_notes"] || "";
    row.dataset.pitchingNotes = tp["pitching_notes"] || "";
    row.dataset.mentalNotes = tp["mental_notes"] || "";
    // drillNotes_row.cells[0].innerText = tp['drill_notes'];
    // prethrowNotes_row.cells[0].innerText = tp['prethrow_notes'];

    plyoTable.innerHTML = "";
    plyo.forEach(dr => {
        const row = plyoTable.insertRow();
        row.dataset.notes = dr.drill_notes || "";
        addCell(row, "Drill Name").innerText = dr.drill_name || "";
        addCell(row, "Ball Weights").innerText = dr.ball_weight || "";
        addCell(row, "Target Velo").innerText = dr.target_velo || "";
        addCell(row, "Throw Count").innerText = dr.throw_count || "";
        addCell(row, "Notes").innerHTML = dr.drill_notes_html || dr.drill_notes || "";
    })

    catchTable.innerHTML = "";
    catchPlay.forEach(dr => {
        const row = catchTable.insertRow();
        row.dataset.notes = dr.drill_notes || "";
        addCell(row, "Drill Name").innerText = dr.drill_name || "";
        addCell(row, "Ball Weights").innerText = dr.ball_weight || "";
        addCell(row, "Target Velo").innerText = dr.target_velo || "";
        addCell(row, "Throw Count").innerText = dr.throw_count || "";
        addCell(row, "Notes").innerHTML = dr.drill_notes_html || dr.drill_notes || "";
    })

    // prethrowTable.innerHTML = "";
    // pre.forEach(pre => {
    //     const row = prethrowTable.insertRow();
    //     addCell(row, "Drill Name").innerText = pre.drill_name;
    //     addCell(row, "Drill Type").innerText = pre.drill_type;
    // })
}
if (editTP_Btn) {
    editTP_Btn.onclick = function () { //edit throwing plan
        const planRow = document.getElementById('throwing_plan_body')?.rows[0];
        if (!planRow) return;

        openModal('editTP-modal');

        //get modal text boxes to populate and update
        const throwing_notes_modal = document.getElementById("throwing-notes");
        const pitching_notes_modal = document.getElementById("pitching-notes");
        const mental_notes_modal = document.getElementById("mental-notes");

        //gets current table values displayed in html, preferring the raw text stored on the plan row
        const notesRow = document.getElementById('throwing_plan_notes_body')?.rows[0];
        const throwing_notes = planRow.dataset.throwingNotes !== undefined ? planRow.dataset.throwingNotes : (notesRow ? notesRow.children[0].innerText : "");
        const pitching_notes = planRow.dataset.pitchingNotes !== undefined ? planRow.dataset.pitchingNotes : (notesRow ? notesRow.children[1].innerText : "");
        const mental_notes = planRow.dataset.mentalNotes !== undefined ? planRow.dataset.mentalNotes : (notesRow ? notesRow.children[2].innerText : "");

        //surface read-only legacy session text when editing an old plan that predates day fields
        const hasDays = THROWING_PLAN_DAYS.some(day => (planRow.dataset[day.key] || "").trim());
        const legacyText = (!hasDays && (planRow.dataset.sessions || "").trim()) ? planRow.dataset.sessions : "";
        const legacyRef = document.getElementById('edit-tp-legacy-ref');
        const legacyTextEl = document.getElementById('edit-tp-legacy-text');
        if (legacyRef && legacyTextEl) {
            legacyTextEl.textContent = legacyText;
            legacyRef.hidden = !legacyText;
        }

        //populates modal fields for editing
        THROWING_PLAN_DAYS.forEach(day => {
            const field = document.getElementById(`edit-tp-${day.key}`);
            field.value = planRow.dataset[day.key] !== undefined ? planRow.dataset[day.key] : "";
        });
        throwing_notes_modal.value = throwing_notes;
        pitching_notes_modal.value = pitching_notes;
        mental_notes_modal.value = mental_notes;

        fillModalRows('edit-tp-plyo-rows', 'tp-drill-row-template', readTableDrillRows('plyo_drills_body'), TP_DRILL_FIELDS);
        fillModalRows('edit-tp-catch-rows', 'tp-drill-row-template', readTableDrillRows('catch_drills_body'), TP_DRILL_FIELDS);
    };
}

saveTP_Btn.onclick = function () {
    const planRow = document.getElementById('throwing_plan_body')?.rows[0];
    if (!planRow) return;

    const updatedFormData = {
        throwing_planID: Number(planRow.id),
        throwing_notes: document.getElementById("throwing-notes").value,
        pitching_notes: document.getElementById("pitching-notes").value,
        mental_notes: document.getElementById("mental-notes").value,
        plyo_drills: readModalRows('edit-tp-plyo-rows', TP_DRILL_FIELDS),
        catch_drills: readModalRows('edit-tp-catch-rows', TP_DRILL_FIELDS)
    }
    THROWING_PLAN_DAYS.forEach(day => {
        updatedFormData[day.key] = document.getElementById(`edit-tp-${day.key}`).value;
    });

    fetch('/api/updateThrowingPlan',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify(updatedFormData)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Update success:', data);
            modalTP.classList.remove('active');
            window.location.reload();
        })
        .catch(error => {
            console.error('Update failed:', error);
            alert('Update failed. See console.');
        });
}


//----------GAME NOTES FUNCTIONS-----------
async function GetGameNotes() {
    date = gameNoteSelect.value;
    if (!date) {
        console.log("Enter a search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getGameNotes',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(date)
            });

        // Check if response is ok before parsing, display to html
        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateGameNotesTable(data);
    }
}
function UpdateGameNotesTable(data) {
    const table = document.getElementById('game_notes_body');
    const row = table.rows[0];

    row.setAttribute("id", data[0]['id'])

    row.cells[0].innerHTML = data[0]['date'];
    row.cells[1].innerHTML = data[0]["opponent"];
    row.cells[2].innerHTML = data[0]["subjective_notes"];
    row.cells[3].innerHTML = data[0]["feel_notes"];
    row.cells[4].innerHTML = data[0]['delivery_notes'];
    row.cells[5].innerHTML = data[0]['mental_notes'];
    row.cells[6].innerHTML = data[0]["post_outing_notes"];

}

//-----------THROWING NOTES FUNCTIONS---------
async function GetThrowingNotes() {
    const notes_data = {
        date: throwingNoteSelect.value,
        time: throwingNoteTimeSelect.value,
    }

    if (!notes_data.date || !notes_data.time) {
        console.log("Enter both search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getThrowingNotes',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(notes_data)
            });

        // Check if response is ok before parsing, display to html
        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateThrowingNotesTable(data);

    }
}
function UpdateThrowingNotesTable(data) {
    const notesTable = document.getElementById('throwing_notes_body');

    notesTable.innerHTML = "";
    data.forEach(data => {
        const row = notesTable.insertRow();
        row.id = data.id;
        row.dataset.notes = data.notes || "";
        addCell(row, "Date").innerText = data.date;
        addCell(row, "Notes").innerHTML = data.notes_html;
        //rebuilt rows need the edit button too, or filtering silently removes the way to edit
        row.insertCell().innerHTML = '<button class="editNotes">Edit Notes</button>';
    })

}

//the notes table is rebuilt whenever it is filtered, so listen on the body instead of
//binding a handler to each button as it is rendered
document.getElementById('throwing_notes_body').addEventListener('click', function (e) {
    const btn = e.target.closest('.editNotes');
    if (!btn) return;

    const rowNotes = btn.closest('tr');
    modalNotes.dataset.sessionID = rowNotes.id;
    document.getElementById('edit-notes-date').value = rowNotes.children[0].innerText.trim();
    //the visible cell is the <br>-formatted version; edit the raw text when the row carries it
    document.getElementById('edit-notes-text').value = rowNotes.dataset.notes !== undefined
        ? rowNotes.dataset.notes
        : rowNotes.children[1].innerText;

    openModal('editNotes-modal');
});

saveNotes_Btn.onclick = function () {
    const updatedNotes = {
        notesID: Number(modalNotes.dataset.sessionID),
        date: document.getElementById("edit-notes-date").value,
        throwing_notes: document.getElementById("edit-notes-text").value
    }

    fetch('/api/updateNotes',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify(updatedNotes)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Update success:', data);
            modalNotes.classList.remove('active');
            window.location.reload();
        })
        .catch(error => {
            console.error('Update failed:', error);
            alert('Update failed. See console.');
        });
}
async function GetThrowingNotesByDay() {
    const notes_data = {
        day: throwingDaySelect.value,
        time: throwingDayTimeSelect.value,
    }

    if (!notes_data.day || !notes_data.time) {
        console.log("Enter both search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getThrowingNotesByDay',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(notes_data)
            });

        // Check if response is ok before parsing, display to html
        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateThrowingNotesTable(data, data.length);

    }
}

//cells built here have to carry the same data-label the template renders, since the
//mobile layout turns those labels into each row's headings
function addCell(row, label) {
    const cell = row.insertCell();
    cell.setAttribute('data-label', label);
    return cell;
}

//---------CHART FUNCTIONS------------
async function getData() {
    const formData = {
        metric: metricSelect.value,
        time: timeframeSelect.value
    }

    if (!formData.metric || !formData.time) {
        console.log("Enter both search criteria")
        return;
    }
    else {
        const response = await fetch('/api/inszn_chart_data',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(formData)
            });

        // Check if response is ok before parsing, display to html
        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        console.log(data)
        updateChart(data)
    }
}

function updateChart(data) {
    clearCharts()
    metricMap = metricSelect.value;
    if (metricMap == "totalThrows7d" || metricMap == "workingThrows7d" || metricMap == "adjustedThrows7d") {
        label_dataX = data.date;
        label_dataY = data[metricMap];
    }
    else if (metricMap == "body_weight") {
        label_dataX = data.date;
        label_dataY = data.body_weight;
    }
    else {
        label_dataX = data.map(row => row.date);
        label_dataY = data.map(row => row[metricMap]);
    }

    const ctx = document.getElementById('chart').getContext('2d');
    updatedChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: label_dataX,
            datasets: [
                {
                    label: metricSelect.selectedOptions[0].text,
                    data: label_dataY,
                    borderWidth: 2,
                    borderColor: PitchCharts.series(0),
                    backgroundColor: PitchCharts.series(0),
                    pointRadius: 2
                }
            ]
        },
        options: metricChartOptions(PitchCharts.isNarrow())
    });
}

//the metric chart is whatever the selects last asked for, so crossing the breakpoint
//re-renders the series on screen rather than dropping back to the empty default
function rebuildMetricChart() {
    const live = (typeof updatedChart !== 'undefined' && updatedChart) ? updatedChart
               : (typeof defaultChart !== 'undefined' ? defaultChart : null);
    if (!live) return;

    const type = live.config.type;
    const data = { labels: live.data.labels, datasets: live.data.datasets };
    clearCharts();

    const ctx = document.getElementById('chart').getContext('2d');
    updatedChart = new Chart(ctx, {
        type: type,
        data: data,
        options: metricChartOptions(PitchCharts.isNarrow())
    });
}

function clearCharts() {
    if (typeof defaultChart !== 'undefined' && defaultChart) {
        defaultChart.destroy()
        defaultChart = null
    }
    if (typeof updatedChart !== 'undefined' && updatedChart) {
        updatedChart.destroy()
        updatedChart = null
    }
}

function initializeChart() {
    const ctx = document.getElementById('chart').getContext('2d');
    defaultChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: [],
            datasets: [
                {
                    label: "Metric",
                    data: [],
                    borderWidth: 2,
                    borderColor: PitchCharts.series(0),
                    backgroundColor: PitchCharts.series(0),
                    pointRadius: 2
                }
            ]
        },
        options: metricChartOptions(PitchCharts.isNarrow())
    });
}

function throwsBreakdownOptions(isNarrow, breakdown) {
    return {
        responsive: true,
        aspectRatio: PitchCharts.plotAspect(isNarrow),
        plugins: { legend: PitchCharts.compactLegend(isNarrow) },
        scales: {
            x: {
                stacked: true,
                //a fixed seven-day window, so every day keeps its label
                ticks: {
                    ...PitchCharts.dateTicks(isNarrow, false),
                    font: { size: isNarrow ? 8 : 11 },
                    //each date shows month/day on the first line with throw and workload counts stacked
                    //below it so seven labels fit side by side on a phone without colliding
                    callback: function (value, index) {
                        const d = breakdown[index];
                        const day = PitchCharts.shortDate(d.date);
                        const adj = Math.round(d.adjusted_throws || 0);
                        return isNarrow
                            ? [day, String(d.total_throws), adj + ' adj']
                            : [day, '(' + d.total_throws + ' | ' + adj + ' adj)'];
                    }
                }
            },
            y: {
                stacked: true,
                beginAtZero: true,
                //the axis title costs width the bars need more than the reader needs the word
                title: { display: !isNarrow, text: 'Throw Count' },
                ticks: PitchCharts.valueTicks(isNarrow)
            }
        }
    };
}

//the metric chart plots whatever range the selects ask for, so its axis has to be
//allowed to thin itself out rather than promise every date a label
function metricChartOptions(isNarrow) {
    return {
        responsive: true,
        aspectRatio: PitchCharts.plotAspect(isNarrow),
        plugins: { legend: PitchCharts.compactLegend(isNarrow) },
        scales: {
            x: { ticks: PitchCharts.dateTicks(isNarrow, true) },
            y: { ticks: PitchCharts.valueTicks(isNarrow) }
        }
    };
}

//stacked bar chart: last 7 throwing days broken into game / high intent / working set / regular / implement / plyo throws
function initializeThrowsBreakdownChart() {
    const dataEl = document.getElementById('throws-breakdown-data');
    const breakdown = JSON.parse(dataEl.textContent);

    const ctx = document.getElementById('throwsBreakdownChart').getContext('2d');
    throwsBreakdownChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: breakdown.map(d => d.date),
            datasets: [
                {
                    label: 'Regular Throws',
                    data: breakdown.map(d => d.other_throws),
                    ...PitchCharts.stackedBarSpec(2, '#ffffff')
                },
                {
                    label: 'Game Throws',
                    data: breakdown.map(d => d.game_throws),
                    ...PitchCharts.stackedBarSpec(0, '#ffffff')
                },
                {
                    label: 'Bullpen / High Intent',
                    data: breakdown.map(d => d.high_intent_throws),
                    ...PitchCharts.stackedBarSpec(5, '#ffffff')
                },
                {
                    label: 'Working Set Throws',
                    data: breakdown.map(d => d.working_set_throws),
                    ...PitchCharts.stackedBarSpec(1, '#ffffff')
                },
                {
                    label: 'Implement Throws',
                    data: breakdown.map(d => d.non_baseball_throws),
                    ...PitchCharts.stackedBarSpec(3, '#ffffff')
                },
                {
                    label: 'Plyo Throws',
                    data: breakdown.map(d => d.plyo_throws),
                    ...PitchCharts.stackedBarSpec(4, '#ffffff')
                }
            ]
        },
        options: throwsBreakdownOptions(PitchCharts.isNarrow(), breakdown)
    });

    UpdateThrowsBreakdownStats(breakdown);
}

function UpdateThrowsBreakdownStats(breakdown) {
    const gameThrows7d = breakdown.reduce((sum, d) => sum + d.game_throws, 0);
    const highIntentThrows7d = breakdown.reduce((sum, d) => sum + (d.high_intent_throws || 0), 0);
    const workingSetThrows7d = breakdown.reduce((sum, d) => sum + d.working_set_throws, 0);
    const nonBaseballThrows7d = breakdown.reduce((sum, d) => sum + d.non_baseball_throws, 0);
    //every segment of the bar is a subset of the day's total throws
    const totalThrows7d = breakdown.reduce((sum, d) => sum + d.total_throws, 0);
    const adjustedThrows7d = Math.round(breakdown.reduce((sum, d) => sum + (d.adjusted_throws || 0), 0));

    const statsEl = document.getElementById('throwsBreakdownStats');
    statsEl.innerHTML = `
        <div class="stat-item"><span class="stat-label">Total (7d)</span><span class="stat-value">${totalThrows7d}</span></div>
        <div class="stat-item"><span class="stat-label">Adjusted (7d)</span><span class="stat-value">${adjustedThrows7d}</span></div>
        <div class="stat-item"><span class="stat-label">High Intent (7d)</span><span class="stat-value">${highIntentThrows7d}</span></div>
        <div class="stat-item"><span class="stat-label">Working Set (7d)</span><span class="stat-value">${workingSetThrows7d}</span></div>
        <div class="stat-item"><span class="stat-label">Game (7d)</span><span class="stat-value">${gameThrows7d}</span></div>
        <div class="stat-item"><span class="stat-label">Implement (7d)</span><span class="stat-value">${nonBaseballThrows7d}</span></div>
    `;
}

