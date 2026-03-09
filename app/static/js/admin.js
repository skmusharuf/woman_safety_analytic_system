function loadSOS() {
    fetch("/admin/sos/active")
        .then(res => res.json())
        .then(data => {
            const list = document.getElementById("sosList");
            list.innerHTML = "";

            data.active_sos_events.forEach(sos => {
                const li = document.createElement("li");
                li.innerHTML = `
                    SOS ID: ${sos.sos_id}
                    <br>
                    <button class="admin-btn" onclick="resolveSOS(${sos.sos_id})">
                        Resolve
                    </button>
                `;
                list.appendChild(li);
            });
        });
}

function resolveSOS(id) {
    fetch("/admin/sos/resolve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sos_id: id })
    })
    .then(res => res.json())
    .then(() => loadSOS());
}
