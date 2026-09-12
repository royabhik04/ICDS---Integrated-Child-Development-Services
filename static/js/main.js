/**
 * ICDS 2.0 Platform - Main Interactive Frontend Logic
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Mobile Sidebar Toggle Handler
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.querySelector('.app-sidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function () {
      sidebar.classList.toggle('show');
    });
  }

  // 2. Initialize Bootstrap Tooltips & Popovers
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
  });

  // 3. Auto-dismiss Alert Messages after 5 seconds
  const autoAlerts = document.querySelectorAll('.alert-dismissible');
  autoAlerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = new bootstrap.Alert(alert);
      bsAlert.close();
    }, 5000);
  });

  // 4. Balanced Meal Builder Interactive Plate Calculator
  const mealBuilderForm = document.getElementById('mealBuilderForm');
  if (mealBuilderForm) {
    const foodCheckboxes = document.querySelectorAll('.meal-food-checkbox');
    const targetGroupSelect = document.getElementById('targetGroupSelect');

    function updateMealPreview() {
      const selectedFoods = [];
      foodCheckboxes.forEach(cb => {
        if (cb.checked) {
          selectedFoods.push({
            id: cb.value,
            name: cb.dataset.name,
            role: cb.dataset.role,
            calories: parseFloat(cb.dataset.calories || 0),
            protein: parseFloat(cb.dataset.protein || 0),
            iron: parseFloat(cb.dataset.iron || 0),
            calcium: parseFloat(cb.dataset.calcium || 0),
            vitC: parseFloat(cb.dataset.vitc || 0)
          });
        }
      });

      // Update Quadrant Labels on Plate
      const carbItem = selectedFoods.find(f => f.role === 'CARB_BASE');
      const proteinItem = selectedFoods.find(f => f.role === 'PROTEIN_ANCHOR');
      const veggieItem = selectedFoods.find(f => f.role === 'VEGGIE_COMPONENT');
      const boosterItem = selectedFoods.find(f => f.role === 'MICRONUTRIENT_BOOSTER');

      document.getElementById('quadCarbName').textContent = carbItem ? carbItem.name : 'Choose Cereal / Millet';
      document.getElementById('quadProteinName').textContent = proteinItem ? proteinItem.name : 'Choose Pulse / Egg / Milk';
      document.getElementById('quadVeggieName').textContent = veggieItem ? veggieItem.name : 'Choose Green Leafy / Veg';
      document.getElementById('quadBoosterName').textContent = boosterItem ? boosterItem.name : 'Choose Citrus / Fruit';

      // Totals
      const totalCalories = selectedFoods.reduce((sum, f) => sum + f.calories, 0);
      const totalProtein = selectedFoods.reduce((sum, f) => sum + f.protein, 0);
      const totalIron = selectedFoods.reduce((sum, f) => sum + f.iron, 0);
      const totalCalcium = selectedFoods.reduce((sum, f) => sum + f.calcium, 0);
      const totalVitC = selectedFoods.reduce((sum, f) => sum + f.vitC, 0);

      document.getElementById('totalCaloriesVal').textContent = Math.round(totalCalories) + ' kcal';
      document.getElementById('totalProteinVal').textContent = totalProtein.toFixed(1) + ' g';
      document.getElementById('totalIronVal').textContent = totalIron.toFixed(1) + ' mg';
      document.getElementById('totalCalciumVal').textContent = Math.round(totalCalcium) + ' mg';
      document.getElementById('totalVitCVal').textContent = totalVitC.toFixed(1) + ' mg';

      // Targets benchmark
      const targetGroup = targetGroupSelect ? targetGroupSelect.value : 'CHILD_UNDER5';
      let rdaCal = 450, rdaProt = 12.0, rdaIron = 4.0;
      if (targetGroup === 'PREGNANT') { rdaCal = 750; rdaProt = 25.0; rdaIron = 12.0; }
      else if (targetGroup === 'LACTATING') { rdaCal = 800; rdaProt = 24.0; rdaIron = 8.0; }
      else if (targetGroup === 'ADOLESCENT_GIRL') { rdaCal = 650; rdaProt = 18.0; rdaIron = 10.0; }

      const calPct = Math.min(100, Math.round((totalCalories / rdaCal) * 100));
      const protPct = Math.min(100, Math.round((totalProtein / rdaProt) * 100));
      const ironPct = Math.min(100, Math.round((totalIron / rdaIron) * 100));

      const calBar = document.getElementById('barCalories');
      const protBar = document.getElementById('barProtein');
      const ironBar = document.getElementById('barIron');

      if (calBar) { calBar.style.width = calPct + '%'; calBar.textContent = calPct + '%'; }
      if (protBar) { protBar.style.width = protPct + '%'; protBar.textContent = protPct + '%'; }
      if (ironBar) { ironBar.style.width = ironPct + '%'; ironBar.textContent = ironPct + '%'; }
    }

    foodCheckboxes.forEach(cb => cb.addEventListener('change', updateMealPreview));
    if (targetGroupSelect) targetGroupSelect.addEventListener('change', updateMealPreview);
    updateMealPreview();
  }

  // 5. Food Comparison Checkbox Limiter (Max 3 Foods)
  const compareCheckboxes = document.querySelectorAll('.food-compare-check');
  if (compareCheckboxes.length > 0) {
    compareCheckboxes.forEach(function (cb) {
      cb.addEventListener('change', function () {
        const checkedCount = document.querySelectorAll('.food-compare-check:checked').length;
        if (checkedCount > 3) {
          this.checked = false;
          alert('You can select a maximum of 3 foods for side-by-side comparison.');
        }
      });
    });
  }
});
