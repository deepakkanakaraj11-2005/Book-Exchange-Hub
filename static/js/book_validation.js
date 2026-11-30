(function () {
  const ALLOWED_EXTS = [".jpg", ".jpeg", ".png", ".webp"];
  const MAX_BYTES = 2 * 1024 * 1024;

  function setError(input, message) {
    clearError(input);
    if (!message) return;
    input.classList.add("is-invalid");
    const err = document.createElement("p");
    err.className = "field-error js-error";
    err.textContent = message;
    input.parentElement.appendChild(err);
  }

  function clearError(input) {
    input.classList.remove("is-invalid");
    input.parentElement.querySelectorAll(".js-error").forEach(function (el) {
      el.remove();
    });
  }

  function isValidIsbn(raw) {
    const clean = raw.replace(/[\s-]+/g, "").toUpperCase();
    if (/^\d{9}[\dX]$/.test(clean)) {
      let sum = 0;
      for (let i = 0; i < 10; i++) {
        const val = clean[i] === "X" ? 10 : Number(clean[i]);
        sum += (10 - i) * val;
      }
      return sum % 11 === 0;
    }
    if (/^\d{13}$/.test(clean)) {
      let sum = 0;
      for (let i = 0; i < 13; i++) {
        sum += Number(clean[i]) * (i % 2 === 0 ? 1 : 3);
      }
      return sum % 10 === 0;
    }
    return false;
  }

  function checkAvatarInput(input) {
    clearError(input);
    if (!input.files || input.files.length === 0) return true;
    const file = input.files[0];
    const lower = file.name.toLowerCase();
    if (!ALLOWED_EXTS.some(function (ext) { return lower.endsWith(ext); })) {
      setError(input, "Allowed image types: JPG, PNG, or WEBP.");
      return false;
    }
    if (file.size > MAX_BYTES) {
      setError(input, "Avatar image must be 2 MB or smaller.");
      return false;
    }
    return true;
  }

  document.querySelectorAll('input[type="file"][name="avatar"]').forEach(function (input) {
    input.addEventListener("change", function () {
      checkAvatarInput(input);
    });
  });

  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      let ok = true;
      const mode = form.getAttribute("data-validate");

      form.querySelectorAll("input, select, textarea").forEach(function (field) {
        clearError(field);
        if (field.hasAttribute("required") && field.type !== "file" && !field.value.trim()) {
          setError(field, "This field cannot be left blank.");
          ok = false;
        }
        if (field.type === "email" && field.value.trim()) {
          if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value.trim())) {
            setError(field, "Enter a valid email address.");
            ok = false;
          }
        }
      });

      const avatar = form.querySelector('input[type="file"][name="avatar"]');
      if (avatar && !checkAvatarInput(avatar)) {
        ok = false;
      }

      if (mode === "book") {
        const title = form.querySelector('[name="title"]');
        const author = form.querySelector('[name="author"]');
        const isbn = form.querySelector('[name="isbn"]');
        const edition = form.querySelector('[name="edition"]');
        const copies = form.querySelector('[name="copy_count"]');

        if (title && title.value.trim().length < 2) {
          setError(title, "Book title must be at least 2 characters.");
          ok = false;
        }
        if (author && author.value.trim().length < 2) {
          setError(author, "Author name must be at least 2 characters.");
          ok = false;
        }
        if (isbn && !isValidIsbn(isbn.value)) {
          setError(isbn, "Enter a valid ISBN-10 or ISBN-13 (checksum failed).");
          ok = false;
        }
        if (edition && (Number(edition.value) < 1 || Number(edition.value) > 50)) {
          setError(edition, "Edition must be between 1 and 50.");
          ok = false;
        }
        if (copies && (Number(copies.value) < 1 || Number(copies.value) > 100)) {
          setError(copies, "Copy count must be between 1 and 100.");
          ok = false;
        }
      }

      if (mode === "inquiry") {
        const days = form.querySelector('[name="borrow_days"]');
        const msg = form.querySelector('[name="message"]');
        if (days && (Number(days.value) < 1 || Number(days.value) > 30)) {
          setError(days, "Borrow duration must be 1 to 30 days.");
          ok = false;
        }
        if (msg && msg.value.trim().length < 10) {
          setError(msg, "Please write at least 10 characters in your request note.");
          ok = false;
        }
      }

      if (!ok) {
        event.preventDefault();
      }
    });
  });
})();
