const amountInput = document.getElementById('amount');

amountInput.addEventListener('input', (e) => {
  let value = e.target.value;

  // Remove everything except digits and decimal point
  value = value.replace(/[^\d.]/g, '');

  // Optional: format value, e.g. to fixed decimals, but keep simple for now
  e.target.value = `$${value}`;
});
