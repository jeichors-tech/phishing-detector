const dropArea = document.getElementById('dropArea');
const fileInput = document.getElementById('fileInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const imagePreview = document.getElementById('imagePreview');
const uploadPrompt = document.getElementById('uploadPrompt');
const loading = document.getElementById('loading');
const results = document.getElementById('results');

let selectedFile = null;

dropArea.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) handleFile(e.target.files[0]);
});

function handleFile(file) {
  selectedFile = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.src = e.target.result;
    imagePreview.style.display = 'block';
    uploadPrompt.style.display = 'none';
    analyzeBtn.disabled = false;
  };
  reader.readAsDataURL(file);
}

analyzeBtn.addEventListener('click', async () => {
  if (!selectedFile) return;

  const formData = new FormData();
  formData.append('file', selectedFile);

  loading.classList.remove('hidden');
  results.classList.add('hidden');
  analyzeBtn.disabled = true;

  try {
    const response = await fetch('/analyze', {
  method: 'POST',
  body: formData
});

    const data = await response.json();

    document.getElementById('threatBadge').innerText = `${data.threat_level} (${data.scam_score}/100)`;
    document.getElementById('threatBadge').className = `score-badge bg-${data.threat_level}`;
    document.getElementById('summaryText').innerText = data.summary;

    const list = document.getElementById('indicatorsList');
    list.innerHTML = '';
    data.flagged_indicators.forEach(item => {
      const li = document.createElement('li');
      li.innerText = item;
      list.appendChild(li);
    });

    results.classList.remove('hidden');
  } catch (err) {
    alert('Failed to analyze image. Make sure the FastAPI backend is running.');
  } finally {
    loading.classList.add('hidden');
    analyzeBtn.disabled = false;
  }
});