const reportNode = document.getElementById("report-data");
const downloadButton = document.getElementById("download-report");
if (reportNode && downloadButton) {
  downloadButton.addEventListener("click", () => {
    const report = JSON.parse(reportNode.textContent);
    const blob = new Blob([JSON.stringify(report, null, 2)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "rsaudit-report.json";
    anchor.click();
    URL.revokeObjectURL(url);
  });
}
const showGenerator = document.getElementById("show-generator");
const generatorPanel = document.getElementById("generator-panel");
if (showGenerator && generatorPanel) {
  showGenerator.addEventListener("click", () => {
    generatorPanel.hidden = !generatorPanel.hidden;
    if (!generatorPanel.hidden) generatorPanel.scrollIntoView({behavior: "smooth", block: "nearest"});
  });
}
const generateModulus = document.getElementById("generate-modulus");
if (generateModulus) {
  generateModulus.addEventListener("click", () => {
    const form = document.createElement("form");
    form.method = "post";
    form.action = "/demo";
    for (const id of ["p_bits", "q_bits"]) {
      const input = document.createElement("input");
      input.type = "hidden";
      input.name = id;
      input.value = document.getElementById(id).value;
      form.appendChild(input);
    }
    document.body.appendChild(form);
    form.submit();
  });
}
