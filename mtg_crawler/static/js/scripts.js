function closeNotifRegister(){
    let errorDj = document.getElementById("errorRegisterDj");

    errorDj.innerHTML = ""
}

function showMore(){
    let filter = document.getElementById("showMore");
    console.log(filter.className);
    if(filter.className == "collapse"){
        document.getElementById("btnShowMore").textContent = "Hide"
        filter.className="collaping";
        filter.className="collapse show";
    }else{
        document.getElementById("btnShowMore").textContent = "Show more"
        filter.className="collaping";
        filter.className="collapse";

    }
}