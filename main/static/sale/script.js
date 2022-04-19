

// for select all checkbox
$(document).ready(function() {
    
    var checkBoxes = $('input[type="checkbox"]');
    $("#btn_inv_print").hide();
    $('#select-all').click(function() {
        var checked = this.checked;
        checkBoxes.each(function() {
        this.checked = checked;
        });

    })
});

// for invoice print button active or deactive
$("table").on("click", "input", function(){

  var cLength = $('input[name="selected_orders"]:checked').length > 0;

  if (cLength){
    $("#btn_inv_print").show();
  }

  else{
    $("#btn_inv_print").hide();
  }
});