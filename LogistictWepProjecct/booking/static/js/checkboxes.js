const selectAll=document.getElementById("selectAll");
        const checkboxes=document.querySelectorAll(".lr-checkbox");
        selectAll.addEventListener("change",
            function () {
                checkboxes.forEach(
                    function (checkbox) {
                        checkbox.checked =selectAll.checked;
                    }
                );
            }
        );