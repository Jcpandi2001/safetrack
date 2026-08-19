function volume_cal() {

    const weight = Number(document.getElementById("weight").value);
    const height = Number(document.getElementById("height").value);
    const length = Number(document.getElementById("length").value);
    const width = Number(document.getElementById("width").value);

    const volume = (width * height * length) / 1000000;

    document.getElementById("result").innerHTML = volume.toFixed(2);

    return volume;
}

document.getElementById("weight").addEventListener("input", volume_cal);