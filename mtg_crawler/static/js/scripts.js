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

function showPassword(){
    let btn = document.getElementById("btnShowPassword");
    let showHide = btn.parentElement.parentElement.getElementsByClassName("form-control");
    
    if(btn.children[0].className == "fa-regular fa-eye")
    {
        btn.innerHTML = '<i class="fa-regular fa-eye-slash"></i>';
        showHide[0].attributes[0].nodeValue = "text";
    }
    else
    {
        btn.innerHTML = '<i class="fa-regular fa-eye"></i>';
        showHide[0].attributes[0].nodeValue = "password";
    }
    
}