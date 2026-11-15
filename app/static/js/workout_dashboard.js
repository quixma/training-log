
//initialize drop down menu selectors
const playerGoalsSelect = document.getElementById('retrieve-player-goals')
const bodyNotesSelect = document.getElementById('retrieve-body-notes')
const bodyNotesTimeSelect = document.getElementById('body-notes-time')
const workoutNotesSelect = document.getElementById('retrieve-workout-notes')
const weeklyTargetsSelect = document.getElementById('retrieve-weekly-targets')
const workoutLogNotesSelect = document.getElementById('retrieve-workout-log-notes')
const workoutLogNotesTimeSelect = document.getElementById('workout-log-notes-time')

//player goals button/modal
var modalGoals = document.getElementById('editGoals-modal')
var editGoals_Btn = document.getElementById('editGoals')
var saveGoalsBtn = document.getElementById('saveGoals')
var rowWkoutGoals = document.getElementById('goals-data-row');

//weekly targets button/modal
var modalTargets = document.getElementById('editWeeklyTargets-modal');
var editTargets_Btn = document.getElementById('editWeeklyTargets');
var saveTargetsBtn = document.getElementById('saveWeeklyTargets');
var rowWeeklyTargets = document.getElementById('targets-data-row');

//notes button/modal
var modalNotes = document.getElementById('editWorkoutNotes-modal');
var editNotes_Btn = document.getElementById('editWorkoutNotes');
var saveNotesBtn = document.getElementById('saveWorkoutNotes');
var rowWkoutNotes = document.getElementById('notes-data-row');

//add event listeners to query on change
playerGoalsSelect.addEventListener("change", GetPlayerGoals);
bodyNotesSelect.addEventListener("change", GetBodyNotes);
bodyNotesTimeSelect.addEventListener("change", GetBodyNotes);
weeklyTargetsSelect.addEventListener("change", GetWeeklyTargets);
workoutNotesSelect.addEventListener("change", GetWorkoutNotes);
workoutLogNotesSelect.addEventListener("change", GetWorkoutLogNotes);
workoutLogNotesTimeSelect.addEventListener("change", GetWorkoutLogNotes);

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

GetPlayerGoals();

//tab control on home screen
function openTab(evt, tabName) {
    document.querySelectorAll('.tabcontent').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tablinks').forEach(t => t.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
    evt.currentTarget.classList.add('active');
}

function openModal(id) {
    document.getElementById(id).classList.add('active');
}

//-----------Player goals functions ---------------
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
                body: JSON.stringify({ plan_type: "workout", date: date })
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
    row.cells[1].innerHTML = data["gym_html"]; //pre-formatted with <br> by the backend
    row.cells[2].innerHTML = data["back_html"];
    row.cells[3].innerHTML = data["nutrition_html"];
    //keep the raw copies in step, so the modal prefills with what was typed
    row.dataset.gym = data["gym"];
    row.dataset.back = data["back"];
    row.dataset.nutrition = data["nutrition"];
}

window.addEventListener('click', function (event) {
    if (event.target == modalGoals) {
        modalGoals.style.display = "none";
    }
});


editGoals_Btn.onclick = function () { //log new player plan goals
    openModal('editGoals-modal');

    //default date to today, clear prior entries so a new dated entry is created
    document.getElementById("goals-date").value = new Date().toISOString().split('T')[0];
    //the raw copies, not the cells: reading the rendered <br> text back would inject
    //newlines into the textarea and compound them on every save
    document.getElementById("goals-gym").value = rowWkoutGoals.dataset.gym || ""; //shows current goals in modal
    document.getElementById("goals-back").value = rowWkoutGoals.dataset.back || "";
    document.getElementById("goals-nutrition").value = rowWkoutGoals.dataset.nutrition || "";
}

saveGoalsBtn.onclick = function () {
    const newGoals = {
        date: document.getElementById("goals-date").value,
        plan_type: "workout", //this dashboard owns the workout goals
        gym: document.getElementById("goals-gym").value,
        back: document.getElementById("goals-back").value,
        nutrition: document.getElementById("goals-nutrition").value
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

//-----------weekly targets functions ---------------
async function GetWeeklyTargets() {
    const weekStart = weeklyTargetsSelect.value;
    if (!weekStart) {
        console.log("Enter a search criteria")
        return;
    }

    const response = await fetch('/api/getWeeklyTargets',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify({ week_start: weekStart })
        });

    if (!response.ok) {
        console.log('Update failed:', await response.text());
        alert('Update failed. See console.');
        return;
    }

    const data = await response.json();
    UpdateWeeklyTargetsTable(data);
}

function UpdateWeeklyTargetsTable(data) {
    const table = document.getElementById('weekly_targets_body');
    const row = table.rows[0];

    row.cells[0].innerText = data["week_label"];
    row.cells[1].innerText = `${data["lift_done"]} / ${data["lift_target"]}`;
    row.cells[2].innerText = `${data["armcare_done"]} / ${data["armcare_target"]}`;
    row.cells[3].innerText = `${data["back_done"]} / ${data["back_target"]}`;
    row.cells[4].innerText = `${data["conditioning_done"]} / ${data["conditioning_target"]}`;

    row.dataset.weekStart = data["week_start"];
    row.dataset.lift = data["lift_target"];
    row.dataset.armcare = data["armcare_target"];
    row.dataset.back = data["back_target"];
    row.dataset.conditioning = data["conditioning_target"];
}

editTargets_Btn.onclick = function () {
    openModal('editWeeklyTargets-modal');

    document.getElementById("targets-date").value = new Date().toISOString().split('T')[0];
    document.getElementById("targets-lift").value = rowWeeklyTargets.dataset.lift ?? "0";
    document.getElementById("targets-armcare").value = rowWeeklyTargets.dataset.armcare ?? "0";
    document.getElementById("targets-back").value = rowWeeklyTargets.dataset.back ?? "0";
    document.getElementById("targets-conditioning").value = rowWeeklyTargets.dataset.conditioning ?? "0";
}

saveTargetsBtn.onclick = function () {
    const newTargets = {
        date: document.getElementById("targets-date").value,
        lift: document.getElementById("targets-lift").value,
        armcare: document.getElementById("targets-armcare").value,
        back: document.getElementById("targets-back").value,
        conditioning: document.getElementById("targets-conditioning").value
    }

    fetch('/api/addWeeklyTargets',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify(newTargets)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Save success:', data);
            modalTargets.classList.remove('active');
            window.location.reload();
        })
        .catch(error => {
            console.error('Save failed:', error);
            alert('Save failed. See console.');
        });
}

//-----------notes functions ---------------
//same shape as the goals block above: the select reads a prior dated entry into the
//panel, and saving always writes a new dated row rather than editing one in place
async function GetWorkoutNotes() {
    const date = workoutNotesSelect.value;
    if (!date) {
        console.log("Enter a search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getWorkoutNotes',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify({ date: date })
            });

        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateWorkoutNotesTable(data);
    }
}

function UpdateWorkoutNotesTable(data) {
    const table = document.getElementById('workout_notes_body');
    const row = table.rows[0];

    row.cells[0].innerText = data["date"];
    row.cells[1].innerHTML = data["notes_html"]; //pre-formatted with <br> by the backend
    //keep the raw copy in step, so the modal prefills with what was typed
    row.dataset.notes = data["notes"];
}

editNotes_Btn.onclick = function () { //log a new dated note
    openModal('editWorkoutNotes-modal');

    //default date to today, prefill with the note on screen so it can be built on
    document.getElementById("notes-date").value = new Date().toISOString().split('T')[0];
    document.getElementById("notes-text").value = rowWkoutNotes.dataset.notes || "";
}

saveNotesBtn.onclick = function () {
    const newNotes = {
        date: document.getElementById("notes-date").value,
        notes: document.getElementById("notes-text").value
    }

    fetch('/api/addWorkoutNotes',
        {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', },
            body: JSON.stringify(newNotes)
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('Save success:', data);
            modalNotes.classList.remove('active');
            window.location.reload();
        })
        .catch(error => {
            console.error('Save failed:', error);
            alert('Save failed. See console.');
        });
}

//-----------workout log notes functions---------------
//the workout log's own notes, driven the same way as the body notes panel below it:
//a date anchors the lookup and the range picks how many notes back from it
async function GetWorkoutLogNotes() {
    const notes_data = {
        date: workoutLogNotesSelect.value,
        time: workoutLogNotesTimeSelect.value,
    }

    if (!notes_data.date || !notes_data.time) {
        console.log("Enter both search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getWorkoutLogNotes',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(notes_data)
            });

        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateWorkoutLogNotesTable(data);
    }
}

function UpdateWorkoutLogNotesTable(data) {
    const tbody = document.getElementById('workoutlognotes_body');

    tbody.innerHTML = "";
    data.forEach(note => {
        const row = tbody.insertRow();
        addCell(row, "Date").textContent = note["Date"];
        addCell(row, "Workout Notes").innerHTML = note["workout_notes"]; //pre-formatted with <br> by the backend
    });
}


//-----------body notes functions---------------
//body notes: a date anchors the lookup and the range picks how many notes back from it
async function GetBodyNotes() {
    const notes_data = {
        date: bodyNotesSelect.value,
        time: bodyNotesTimeSelect.value,
    }

    if (!notes_data.date || !notes_data.time) {
        console.log("Enter both search criteria")
        return;
    }
    else {
        const response = await fetch('/api/getBodyNotes',
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', },
                body: JSON.stringify(notes_data)
            });

        if (!response.ok) {
            console.log('Update failed:', await response.text());
            alert('Update failed. See console.');
            return;
        }

        const data = await response.json();
        UpdateBodyNotesTable(data);
    }
}

function UpdateBodyNotesTable(data) {
    const tbody = document.getElementById('bodynotes_body');

    tbody.innerHTML = "";
    data.forEach(note => {
        const row = tbody.insertRow();
        addCell(row, "Date").textContent = note["Date"];
        addCell(row, "Body Notes").innerHTML = note["body_notes"]; //pre-formatted with <br> by the backend
    });
}


//cells built here have to carry the same data-label the template renders, since the
//mobile layout turns those labels into each row's headings
function addCell(row, label) {
    const cell = row.insertCell();
    cell.setAttribute('data-label', label);
    return cell;
}
