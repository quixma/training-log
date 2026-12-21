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

//removes the row the user picked; with nothing picked it falls back to the last row
function deleteSelectedRow(containerId, rowClass) {
    const container = document.getElementById(containerId); //parent element of all the rows
    const divElements = container.querySelectorAll(`.${rowClass}`); //divs in which the rows live
    const rowAmount = divElements.length;
    if (rowAmount === 0) return;

    const picked = container.querySelector(`.${rowClass}.selected`);
    (picked || divElements[rowAmount - 1]).remove();
}

//clicking or tabbing into a row picks it as the one the remove button acts on. one pick
//per container. delegated from the document because rows are added after load
function selectFormRow(event) {
    const row = event.target.closest('.plyo-drill-row, .catch-drill-row, .prethrow-row');
    if (!row) {
        return;
    }
    row.parentElement.querySelectorAll(':scope > .selected').forEach(other => {
        if (other !== row) {
            other.classList.remove('selected');
        }
    });
    row.classList.add('selected');
}
document.addEventListener('click', selectFormRow);
document.addEventListener('focusin', selectFormRow);

function addPlyoDrillRow(values) {
    const container = document.getElementById('plyo-drills-container');
    const newRow = document.createElement('div');
    newRow.classList.add('plyo-drill-row');
    newRow.innerHTML = `
      <input type="text" name="plyo_drill_name[]" placeholder="Drill Name">
      <input type="text" name="plyo_ball_weight[]" placeholder="Ball Weights">
      <input type="text" name="plyo_target_velo[]" placeholder="Target Velo (e.g. 65-71)">
      <input type="text" name="plyo_throw_count[]" placeholder="Throws">
      <input type="text" name="plyo_drill_notes[]" placeholder="Notes">
    `;
    container.appendChild(newRow);
    if (values) {
        newRow.querySelector('input[name="plyo_drill_name[]"]').value = values.drill_name || "";
        newRow.querySelector('input[name="plyo_ball_weight[]"]').value = values.ball_weight || "";
        newRow.querySelector('input[name="plyo_target_velo[]"]').value = values.target_velo || "";
        newRow.querySelector('input[name="plyo_throw_count[]"]').value = values.throw_count || "";
        newRow.querySelector('input[name="plyo_drill_notes[]"]').value = values.drill_notes || "";
    } else {
        clearRow(newRow);
    }
}

function deletePlyoDrillRow() {
    deleteSelectedRow('plyo-drills-container', 'plyo-drill-row');
}

function addCatchDrillRow(values) {
    const container = document.getElementById('catch-drills-container');
    const newRow = document.createElement('div');
    newRow.classList.add('catch-drill-row');
    newRow.innerHTML = `
      <input type="text" name="catch_drill_name[]" placeholder="Drill Name">
      <input type="text" name="catch_ball_weight[]" placeholder="Ball Weights">
      <input type="text" name="catch_target_velo[]" placeholder="Target Velo (e.g. 65-71)">
      <input type="text" name="catch_throw_count[]" placeholder="Throws">
      <input type="text" name="catch_drill_notes[]" placeholder="Notes">
    `;
    container.appendChild(newRow);
    if (values) {
        newRow.querySelector('input[name="catch_drill_name[]"]').value = values.drill_name || "";
        newRow.querySelector('input[name="catch_ball_weight[]"]').value = values.ball_weight || "";
        newRow.querySelector('input[name="catch_target_velo[]"]').value = values.target_velo || "";
        newRow.querySelector('input[name="catch_throw_count[]"]').value = values.throw_count || "";
        newRow.querySelector('input[name="catch_drill_notes[]"]').value = values.drill_notes || "";
    } else {
        clearRow(newRow);
    }
}

function deleteCatchDrillRow() {
    deleteSelectedRow('catch-drills-container', 'catch-drill-row');
}

function addPreThrowDrillRow() {
    const container = document.getElementById('prethrow-container');
    const newRow = document.createElement('div');
    newRow.classList.add('prethrow-row');
    newRow.innerHTML = `
      <input type="text" name="prethrow_name[]" placeholder="Drill Name">
      <select autocomplete="off" name="prethrow_drill_type[]">
        <option value =""> Drill Type </option>
      	<option value = "Medball">Medball</option>
      	<option value = "CVB">CVB</option>
      	<option value = "AB">AB</option>
		<option value = "Club">Club</option>
        <option value = "Plyo">Plyo</option>
      </select>
    `;
    container.appendChild(newRow);
    clearRow(newRow);
}

function deletePreThrowDrillRow() {
    deleteSelectedRow('prethrow-container', 'prethrow-row');
}

const importThrowingPlanSelect = document.getElementById('import-throwing-plan');
if (importThrowingPlanSelect) {
    importThrowingPlanSelect.addEventListener('change', ImportPriorThrowingPlan);
}

async function ImportPriorThrowingPlan() {
    const date = importThrowingPlanSelect.value;
    const legacyRef = document.getElementById('legacy-sessions-ref');
    const legacyTextEl = document.getElementById('legacy-sessions-text');
    if (!date) {
        if (legacyRef) legacyRef.hidden = true;
        return;
    }

    const response = await fetch('/api/getInsznThrowingPlan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(date)
    });

    if (!response.ok) {
        console.log('Import failed:', await response.text());
        alert('Import failed. See console.');
        return;
    }

    const data = await response.json();
    const tp = data.tp || {};
    const plyo = data.plyo_drills || [];
    const catchPlay = data.catch_drills || [];

    document.getElementById('throwing-block').value = tp.throwing_block || "";
    THROWING_PLAN_DAYS.forEach(day => {
        document.getElementById(day.key).value = tp[day.key] || "";
    });
    //older plans stored their schedule in throwing_sessions; show it read-only above the
    //day grid so the user can see and copy it into Monday-Sunday
    const hasDays = THROWING_PLAN_DAYS.some(day => (tp[day.key] || "").trim());
    const legacyText = (!hasDays && (tp.throwing_sessions || "").trim()) ? tp.throwing_sessions : "";
    if (legacyRef && legacyTextEl) {
        legacyTextEl.textContent = legacyText;
        legacyRef.hidden = !legacyText;
    }
    document.getElementById('throwing-notes').value = tp.throwing_notes || "";
    document.getElementById('pitching-notes').value = tp.pitching_notes || "";
    document.getElementById('mental-notes').value = tp.mental_notes || "";

    const plyoContainer = document.getElementById('plyo-drills-container');
    plyoContainer.innerHTML = "";
    if (plyo.length > 0) {
        plyo.forEach(dr => addPlyoDrillRow(dr));
    } else {
        addPlyoDrillRow();
    }

    const catchContainer = document.getElementById('catch-drills-container');
    catchContainer.innerHTML = "";
    if (catchPlay.length > 0) {
        catchPlay.forEach(dr => addCatchDrillRow(dr));
    } else {
        addCatchDrillRow();
    }
}