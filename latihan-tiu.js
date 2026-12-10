(() => {
  const practice = document.querySelector('[data-practice]');
  if (!practice) return;

  const questions = [...practice.querySelectorAll('[data-practice-question]')];
  const progress = practice.querySelector('.practice-progress');
  const meter = progress.querySelector('.practice-meter');
  const score = progress.querySelector('.practice-score');
  const reset = progress.querySelector('.practice-reset');
  const results = new Map();

  function updateProgress() {
    const correct = [...results.values()].filter(Boolean).length;
    score.textContent = results.size
      ? correct + ' benar · ' + results.size + ' dari ' + questions.length + ' sudah diperiksa'
      : '0 dari ' + questions.length + ' sudah diperiksa';
    meter.value = results.size;
    reset.disabled = !questions.some((question) =>
      question.querySelector('input[type="radio"]:checked') || question.querySelector('details').open
    );
  }

  questions.forEach((question) => {
    const form = question.querySelector('form');
    const feedback = form.querySelector('.practice-feedback');
    const details = question.querySelector('details');
    form.querySelector('.practice-check').hidden = false;

    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const selected = form.querySelector('input[type="radio"]:checked');
      if (!selected) {
        form.querySelector('input[type="radio"]').focus();
        feedback.textContent = 'Pilih satu jawaban dulu.';
        return;
      }

      const correct = selected.value === question.dataset.correct;
      results.set(question, correct);
      feedback.dataset.result = correct ? 'correct' : 'incorrect';
      feedback.textContent = correct
        ? 'Benar. Buka pembahasan untuk membandingkan langkah Anda.'
        : 'Belum tepat. Coba lagi atau buka pembahasan.';
      updateProgress();
    });

    form.addEventListener('change', () => {
      results.delete(question);
      feedback.textContent = '';
      delete feedback.dataset.result;
      updateProgress();
    });
    details.addEventListener('toggle', updateProgress);
  });

  reset.addEventListener('click', () => {
    questions.forEach((question) => {
      question.querySelector('form').reset();
      const feedback = question.querySelector('.practice-feedback');
      feedback.textContent = '';
      delete feedback.dataset.result;
      question.querySelector('details').open = false;
    });
    results.clear();
    updateProgress();
    practice.querySelector('#bagian-latihan a').focus();
  });

  progress.hidden = false;
  updateProgress();
})();
