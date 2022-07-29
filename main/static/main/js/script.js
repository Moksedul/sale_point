//for search function in options/selections
$(document).ready(function ()
{


    $("#seller").select2({});


});

//for search menu hide and show
$(document).ready(function(){
	$("#formFields").hide();
	$("#showSearch1").hide();

  	$("#showSearch").click(function()
		{   $("#search-form-container").css("height", "auto");
			$("#formFields").show();
			$("#showSearch").hide();
			$("#showSearch1").show();

		});

	$("#showSearch1").click(function()
		{   $("#search-form-container").css("height", "35px");
			$("#formFields").hide();
			$("#showSearch").show();
			$("#showSearch1").hide();

		});
});
//for search menu hide and show


//for table header fixed (Sticky) at the top
var tableOffset = $("#table-1").offset().top;
var $header = $("#table-1 > thead").clone();
var $fixedHeader = $("#header-fixed").append($header);

$(window).bind("scroll", function() {
    var offset = $(this).scrollTop();

    if (offset >= tableOffset && $fixedHeader.is(":hidden")) {
        $fixedHeader.show();
    }
    else if (offset < tableOffset) {
        $fixedHeader.hide();
    }
});