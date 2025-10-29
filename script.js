document.getElementById('password').addEventListener('input', function () {
    const password = this.value;

    fetch('/check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password })
    })
        .then(res => res.json())
        .then(data => {
            let html = `<p><strong>القوة / Strength:</strong> ${data.strength}</p>`;
            if (data.suggestions.length > 0) {
                html += "<ul>";
                data.suggestions.forEach(s => {
                    html += `<li>${s}</li>`;
                });
                html += "</ul>";
            } else {
                html += "<p>كلمة المرور قوية / Strong password.</p>";
            }
            document.getElementById('result').innerHTML = html;
        });
});
