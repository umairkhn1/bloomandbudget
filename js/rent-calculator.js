/* Rent affordability calculator. Plain DOM, no dependencies. */
(function () {
  var pay = document.getElementById('calc-pay');
  var bills = document.getElementById('calc-bills');
  var save = document.getElementById('calc-save');
  if (!pay || !bills || !save) return;

  var outComfort = document.getElementById('out-comfort');
  var outStretch = document.getElementById('out-stretch');
  var outLeft = document.getElementById('out-left');
  var outSave = document.getElementById('out-save');

  function money(n) {
    var neg = n < 0;
    var s = Math.abs(Math.round(n)).toLocaleString('en-US');
    return (neg ? '-$' : '$') + s;
  }

  function num(el) {
    var v = parseFloat(el.value);
    return isFinite(v) && v > 0 ? v : 0;
  }

  function update() {
    var p = num(pay);
    if (!p) {
      outComfort.textContent = outStretch.textContent = outLeft.textContent = outSave.textContent = '\u2014';
      return;
    }
    var b = num(bills);
    var s = num(save);
    var comfort = p * 0.30;
    var stretch = p * 0.35;
    var left = p - comfort - b;
    outComfort.textContent = money(comfort);
    outStretch.textContent = money(stretch);
    outLeft.textContent = money(left);
    if (!s) {
      outSave.textContent = 'not set';
    } else if (left - s >= 0) {
      outSave.textContent = 'fits, ' + money(left - s) + ' spare';
    } else {
      outSave.textContent = 'short by ' + money(s - left);
    }
  }

  [pay, bills, save].forEach(function (el) {
    el.addEventListener('input', update);
  });
  update();
})();
