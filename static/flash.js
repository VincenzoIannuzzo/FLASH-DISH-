function validator(event){
    var select = document.getElementById("select_items");
    var index = select.selectedIndex; 
    var selected = select.options[index];
    var value = selected.value; 

    if (value == ""){
        event.preventDefault(); 
        select.classList.add("is-invalid"); 
    }else{
        select.classList.remove("is-invalid"); 
    }
}

