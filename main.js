document.addEventListener("DOMContentLoaded", function () {
  // --- "Run Now" Button Logic ---
  const runNowBtn = document.getElementById("run-now-btn");
  if (runNowBtn) {
    runNowBtn.addEventListener("click", function () {
      const spinner = runNowBtn.querySelector(".spinner-border");
      const icon = runNowBtn.querySelector(".bi");

      // Disable button and show spinner
      runNowBtn.disabled = true;
      spinner.classList.remove("d-none");
      icon.classList.add("d-none");

      fetch("/api/run-now", {
        method: "POST",
      })
        .then((response) => response.json())
        .then((data) => {
          if (data.status === "success") {
            // Wait a moment, then reload to show new data
            setTimeout(() => {
              window.location.reload();
            }, 2000);
          } else {
            alert("An error occurred: " + data.message);
          }
        })
        .catch((error) => {
          console.error("Error:", error);
          alert("An error occurred while trying to run the prompts.");
        })
        .finally(() => {
          // Re-enable button and hide spinner (though page will reload)
          runNowBtn.disabled = false;
          spinner.classList.add("d-none");
          icon.classList.remove("d-none");
        });
    });
  }

  // --- Chart.js Logic ---
  const ctx = document.getElementById("mentionsChart");
  if (ctx) {
    fetch("/api/chart-data")
      .then((response) => response.json())
      .then((data) => {
        new Chart(ctx, {
          type: "line",
          data: data,
          options: {
            responsive: true,
            plugins: {
              legend: { position: "top" },
              title: { display: false },
            },
          },
        });
      });
  }
});
