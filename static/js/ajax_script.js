$(document).ready(function () {
    console.log("DOM is ready!");

    // Create Todo
    $("#todo_create_btn").click(function (event) {
    event.preventDefault();

    const title = $("#title").val();
    const description = $("#description").val();

    $.ajax({
        url: "/create/",
        method: "POST",
        data: {
            title: title,
            description: description,
            csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val()
        },
        success: function (response) {
            $("#acknowledge").text(response.message);
            $("#error").text("");
            $("#title").val("");
            $("#description").val("");

            // Build and append the new todo card dynamically
            const newTodoHtml = `
                <div class="card my-3">
                    <div class="card-body">
                        <h5 class="card-title">${response.todo.title}</h5>
                        <p class="card-text">${response.todo.description}</p>
                        <p>Status: <strong>${response.todo.is_completed ? "Completed" : "Pending"}</strong></p>

                        <form method="POST" action="/update/${response.todo.id}/" class="d-inline">
                            <input type="hidden" name="csrfmiddlewaretoken" value="${$("input[name=csrfmiddlewaretoken]").val()}">
                            <button class="btn btn-sm btn-warning">Edit</button>
                        </form>

                        <form method="POST" action="/delete/${response.todo.id}/" class="d-inline">
                            <input type="hidden" name="csrfmiddlewaretoken" value="${$("input[name=csrfmiddlewaretoken]").val()}">
                            <button class="btn btn-sm btn-danger">Delete</button>
                        </form>
                    </div>
                </div>
            `;

            $("#todo_list").prepend(newTodoHtml); // Add the new todo to the top
        },
        error: function (error) {
            $("#error").text(error.responseJSON.error || "Error occurred");
        }
    });
});


    // // Delete Todo
    // $("#todo_list").on("click", ".delete-btn", function () {
    //     const card = $(this).closest(".card");
    //     const todoId = card.data("id");

    //     $.ajax({
    //         url: `/delete/${todoId}/`,
    //         method: "POST",
    //         data: {
    //             csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val()
    //         },
    //         success: function (response) {
    //             $("#acknowledge").text(response.message);
    //             $("#error").text("");
    //             card.remove();
    //         },
    //         error: function (error) {
    //             $("#error").text(error.responseJSON.error || "Error occurred");
    //         }
    //     });
    // });

    // // Edit Todo
    // $("#todo_list").on("click", ".edit-btn", function () {
    //     const card = $(this).closest(".card");
    //     const todoId = card.data("id");
    //     const title = prompt("Edit Title:", card.find(".card-title").text());
    //     const description = prompt("Edit Description:", card.find(".card-text").text());
    //     const is_completed = confirm("Mark as completed?");

    //     $.ajax({
    //         url: `/update/${todoId}/`,
    //         method: "POST",
    //         data: {
    //             title: title,
    //             description: description,
    //             is_completed: is_completed,
    //             csrfmiddlewaretoken: $("input[name=csrfmiddlewaretoken]").val()
    //         },
    //         success: function (response) {
    //             $("#acknowledge").text(response.message);
    //             $("#error").text("");
    //             location.reload(); // Refresh to see changes
    //         },
    //         error: function (error) {
    //             $("#error").text(error.responseJSON.error || "Error occurred");
    //         }
    //     });
    // });
});
