const tableBody = document.querySelector("#itemTable tbody");
const addButton = document.querySelector("#addItem");

addButton.addEventListener("click", function () {

    const row = document.createElement("tr");
    
    row.innerHTML = `

        <td>
            <select class="item" name="item">
                <option value="">Select Item</option>
                <option value="1">Cotton Box</option>
                <option value="2">Poly Bag</option>
                <option value="3">Wooden Crate</option>
                <option value="4">Plastic Drum</option>
                <option value="5">Drum</option>
            </select>
        </td>

        <td>
            <input type="number" class="qty" name="quantity" min="0">
        </td>

        <td>
            <input type="number" class="weight" name="weight" min="0" step="0.01">
        </td>

        <td>
            <input type="number" class="rate" name="rate" min="0" step="0.01">
        </td>

        <td>
            <input type="number" class="charge" name="charge" readonly >
        </td>

        <td>
            <button type="button" class="remove"> Remove </button>
        </td>

    `;

    tableBody.appendChild(row);

    const weightInput = row.querySelector(".weight");
    const rateInput = row.querySelector(".rate");

    weightInput.addEventListener("input",calculateRow);

    rateInput.addEventListener("input",calculateRow);

});

function calculateRow(event) {
    const row = event.target.closest("tr");
    const weight =parseFloat(row.querySelector(".weight").value) || 0;

    const rate =parseFloat(row.querySelector(".rate").value) || 0;
    const charge = weight * rate;

    row.querySelector(".charge").value =charge.toFixed(2);

    updateTotals();
}

function updateTotals() {

    let totalWeight = 0;
    let totalCharge = 0;
   document.querySelectorAll("#itemTable tbody tr")
        .forEach(function (row) {
            const weight =parseFloat(row.querySelector(".weight").value) || 0;
            const charge =parseFloat(row.querySelector(".charge").value) || 0;
            totalWeight += weight;
            totalCharge += charge;
        });

    document.getElementById("totalWeight").textContent =totalWeight.toFixed(2);
    document.getElementById("totalCharge").textContent =totalCharge.toFixed(2);

}