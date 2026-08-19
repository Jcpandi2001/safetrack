
const selectAll =document.getElementById("selectAll");
const checkboxes =document.querySelectorAll(".shipment-checkbox");
    if (selectAll) {
        selectAll.addEventListener("change",
            function () {
                checkboxes.forEach(
                    function (checkbox) {
                        checkbox.checked =
                            selectAll.checked;
                    }
                );
            }
        );
    }

