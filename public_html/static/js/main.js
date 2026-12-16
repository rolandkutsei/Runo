/* Projekt Runo */

/* Kevin */

/* Tehisaru kasutamine */ 
/* On kasutatud Google Gemini ja VS Code Copilot AI */

/*Drop-down menu function where if one option is chosen, the other is locked down.*/

const dropdowns = document.querySelectorAll(".dropdown");

    dropdowns.forEach((dropdown) => {
      const btn = dropdown.querySelector(".dropbtn");
      const defaultText = btn.textContent.trim();

      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (dropdown.classList.contains("locked")) return;

        dropdowns.forEach((d) => {
          if (d !== dropdown) d.classList.remove("open");
        });

        dropdown.classList.toggle("open");
      });

      dropdown.querySelectorAll(".dropdown-content a").forEach((option) => {
        option.addEventListener("click", (e) => {
          e.preventDefault();

          if (option.classList.contains("reset-option")) {
            btn.textContent = defaultText;
            dropdown.classList.remove("selected", "open");
            dropdowns.forEach((d) => {
              d.classList.remove("locked");
              d.querySelector(".dropbtn").disabled = false;
            });
            return;
          }

          btn.textContent = option.textContent;
          dropdown.classList.add("selected");
          dropdown.classList.remove("open");

          dropdowns.forEach((d) => {
            if (d !== dropdown) {
              d.classList.add("locked");
              d.classList.remove("open", "selected");
              d.querySelector(".dropbtn").disabled = true;
            }
          });
        });
      });
    });

    window.addEventListener("click", () => {
      dropdowns.forEach((d) => d.classList.remove("open"));
    });

/* This makes sure the calendar works properly and that the end date is always after the start date */

const startDate = document.getElementById("start-date");
const endDate = document.getElementById("end-date");

const yesterday = new Date();
yesterday.setDate(yesterday.getDate() - 1);

const year = yesterday.getFullYear();
const month = String(yesterday.getMonth() + 1).padStart(2, "0");
const day = String(yesterday.getDate()).padStart(2, "0");
const maxDate = `${year}-${month}-${day}`;

startDate.max = maxDate;
endDate.max = maxDate;

startDate.addEventListener("change", () => {
  if (startDate.value && startDate.value > maxDate) {
    startDate.value = maxDate;
  }
  if (endDate.value && startDate.value > endDate.value) {
    startDate.value = endDate.value;
  }
  endDate.min = startDate.value;
});

endDate.addEventListener("change", () => {
  if (endDate.value && endDate.value > maxDate) {
    endDate.value = maxDate;
  }
  if (startDate.value && endDate.value < startDate.value) {
    endDate.value = startDate.value;
  }
  startDate.max = endDate.value || maxDate;
});

/* This makes sure that User cannot insert a non-numeric value */

const amountInput = document.getElementById("invest-amount");

amountInput.addEventListener("input", () => {
  let value = amountInput.value.replace(/[^0-9.]/g, "");

  if (value.startsWith(".")) {
    value = "0" + value;
  }

  const parts = value.split(".");
  if (parts.length > 2) {
    value = parts[0] + "." + parts.slice(1).join("");
  }

  if (amountInput.value !== value) {
    amountInput.value = value;
  }
});

// ok //

document.querySelector(".calc-button").addEventListener("click", async () => {
  const valitudNupp = document.querySelector(".dropdown.selected .dropbtn");
  const start = document.getElementById("start-date").value;
  const end = document.getElementById("end-date").value;
  const total = document.getElementById("invest-amount").value;

  if (!valitudNupp || !start || !end || !total) {
    alert("Palun täitke kõik väljad!");
    return;
  }

  const params = new URLSearchParams({
    investment: valitudNupp.textContent.trim(),
    start,
    end,
    total,
  });

  const vastus = await fetch(`cgi-bin/api.py?${params.toString()}`);
  const andmed = await vastus.json();

  if (!vastus.ok) {
    alert(andmed.viga || "Arvutamisel tekkis viga");
    return;
  }

  document.getElementById("invested-value").textContent = andmed.investeeritud;
  document.getElementById("final-value").textContent = andmed.endvaartus;
  document.getElementById("change-value").textContent = andmed.muutus;
  document.getElementById("graph-container").innerHTML = andmed.tabel_html;
});

// ok //

const urlParams = new URLSearchParams(window.location.search);
const valitudVara = urlParams.get("investment");

if (valitudVara) {
  dropdowns.forEach((dropdown) => {
    const btn = dropdown.querySelector(".dropbtn");
    const sobivValik = Array.from(dropdown.querySelectorAll(".dropdown-content a")).find(
      (a) => !a.classList.contains("reset-option") && a.textContent.trim() === valitudVara
    );

    if (sobivValik) {
      btn.textContent = valitudVara;
      dropdown.classList.add("selected");
    } else {
      dropdown.classList.add("locked");
      btn.disabled = true;
    }
  });
}

if (startDate.value) {
  endDate.min = startDate.value;
}
if (endDate.value) {
  startDate.max = endDate.value;
}