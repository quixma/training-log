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
    const row = event.target.closest('.drill-row');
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

function addDrillRow() {
    const container = document.getElementById('drills-container');
    const newRow = document.createElement('div');
    newRow.classList.add('drill-row');
    newRow.innerHTML = `
      <select autocomplete="off" name="implement_type[]">
        <option value="">Implement</option>
        <option value="baseball">Baseball</option>
        <option value="plyo">Plyo</option>
        <option value="softball">Softball</option>
        <option value="club">Club</option>
        <option value="football">Football</option>
        <option value="javelin">Javelin</option>
      </select>
      <select autocomplete="off" name="throw_type[]">
        <option value="">Intensity</option>
        <option value="warmup">Warmup</option>
        <option value="regular">Regular</option>
        <option value="working_set">Working Set</option>
        <option value="high_intensity">High Intensity</option>
      </select>
      <select autocomplete="off" name="drill_ball_weight[]">
        <option value="">Ball Weight</option>
        <option value="3">3</option>
        <option value="3.5">3.5</option>
        <option value="4">4</option>
        <option value="5">5</option>
        <option value="6">6</option>
        <option value="7">7</option>
        <option value="9">9</option>
        <option value="11">11</option>
        <option value="16">16</option>
        <option value="21">21</option>
        <option value="32">32</option>
        <option value="48">48</option>
        <option value="64">64</option>
      </select>
      <input type="number" name="throw_count[]" placeholder="Throw Count" min="1">
    `;
    container.appendChild(newRow);
}

function deleteDrillRow() {
    deleteSelectedRow('drills-container', 'drill-row');
}

function addVeloRow() {
    const container = document.getElementById('velos-container');
    const newRow = document.createElement('div');
    newRow.classList.add('drill-row', 'velo-row');
    newRow.innerHTML = `
      <input type="text" name="velo_constraint[]" placeholder="Constraint">
      <select autocomplete="off" name="velo_ball_weight[]">
        <option value="">Ball Weight</option>
        <option value="3">3</option>
        <option value="3.5">3.5</option>
        <option value="4">4</option>
        <option value="5">5</option>
        <option value="6">6</option>
        <option value="7">7</option>
        <option value="9">9</option>
        <option value="11">11</option>
        <option value="16">16</option>
        <option value="21">21</option>
        <option value="32">32</option>
        <option value="48">48</option>
        <option value="64">64</option>
      </select>
      <input type="text" name="velo_range[]" placeholder="Velo Range">
    `;
    container.appendChild(newRow);
}

function deleteVeloRow() {
    deleteSelectedRow('velos-container', 'drill-row');
}