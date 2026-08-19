const wrapper = document.querySelector(".logreg-box");
const calculateBtn = document.getElementById("calculateBtn");
const backBtn = document.querySelector(".backBtn");

calculateBtn.addEventListener("click",(e)=>{
    e.preventDefault();

    let weight = Number(document.getElementById("weight").value);
    let width = Number(document.getElementById("width").value);
    let height = Number(document.getElementById("height").value);
    let length = Number(document.getElementById("length").value);
    let insurance = document.getElementById("insurance").checked;
    let handling = document.getElementById("handling").checked;
    // Charges
    let weightCharge = weight * 20;
    let volume = (length * width * height) / 1000000;
    let volumeCharge = volume * 500;
    let insuranceCharge = insurance ? 300 : 0;
    let handlingCharge = handling ? 200 : 0;

    let total = weightCharge +
                volumeCharge +
                insuranceCharge +
                handlingCharge;

    // Display
    
    document.getElementById("weightCharge").innerHTML =
        "₹" + weightCharge.toFixed(2);

    document.getElementById("volumeCharge").innerHTML =
        "₹" + volumeCharge.toFixed(2);

    document.getElementById("insuranceCharge").innerHTML =
        "₹" + insuranceCharge.toFixed(2);

    document.getElementById("handlingCharge").innerHTML =
        "₹" + handlingCharge.toFixed(2);

    document.getElementById("totalCost").innerHTML =
        "₹" + total.toFixed(2);

    wrapper.classList.add("active");

});

backBtn.addEventListener("click",()=>{

    wrapper.classList.remove("active");

});