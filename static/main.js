// Prévia da imagem
const input = document.getElementById('imageInput');
const preview = document.getElementById('preview');

if (input && preview) {
  input.addEventListener('change', () => {
    const file = input.files && input.files[0];
    if (!file) { preview.classList.add('d-none'); return; }
    const reader = new FileReader();
    reader.onload = e => {
      preview.src = e.target.result;
      preview.classList.remove('d-none');
    };
    reader.readAsDataURL(file);
  });
}

// Validação simples do Bootstrap
(() => {
  const forms = document.querySelectorAll('.needs-validation');
  Array.from(forms).forEach(form => {
    form.addEventListener('submit', event => {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add('was-validated');
    }, false);
  });
})();
