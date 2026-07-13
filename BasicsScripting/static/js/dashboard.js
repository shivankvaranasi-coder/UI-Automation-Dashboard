async function runScript(id) {

    const response = await fetch(`/run/${id}`, {
        method: 'POST'
    });

    const result = await response.json();

    alert(
        "Status: " + result.status +
        "\n\nOutput:\n" + result.output +
        "\n\nError:\n" + result.error
    );
}

async function deleteScript(id) {

    let confirmDelete = confirm(
        "Are you sure you want to delete this script?"
    );

    if (!confirmDelete) {
        return;
    }

    await fetch(`/scripts/${id}`, {
        method: 'DELETE'
    });

    location.reload();
}

async function loadStats() {
 let response=await fetch('/stats');
 let data=await response.json();
 document.getElementById("totalScripts").innerText=data.total_scripts;
 document.getElementById("passedScripts").innerText=data.passed;
 document.getElementById("failedScripts").innerText=data.failed;
}

loadStats();