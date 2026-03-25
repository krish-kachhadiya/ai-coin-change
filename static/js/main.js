// ============================================================
//  AI-Coin Change — Frontend Logic
//  main.js — Handles API calls and UI updates
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    fetchCurrencies(); // Load coins like ₹20 on startup

    const genBtn = document.getElementById('generate-btn');
    if (genBtn) {
        genBtn.addEventListener('click', generateChange);
    }
});

// ── FETCH COINS DYNAMICALLY ──
async function fetchCurrencies() {
    try {
        const response = await fetch('/currencies');
        const data = await response.json();
        
        const currency = document.getElementById('currency-select').value;
        const coinList = document.getElementById('coin-list');
        const symbolDisplay = document.getElementById('currency-symbol');

        if (data[currency]) {
            symbolDisplay.innerText = data[currency].symbol;
            coinList.innerHTML = ''; // Clear old coins
            
            // This loop will now show the ₹20 coin from the backend
            data[currency].coins.forEach(coin => {
                const coinEl = document.createElement('div');
                coinEl.className = 'coin-item';
                coinEl.innerHTML = `<span class="coin-icon">🪙</span> ${data[currency].symbol}${coin}`;
                coinList.appendChild(coinEl);
            });
        }
    } catch (err) {
        console.error("Failed to load coins:", err);
    }
}

// ── GENERATE CHANGE ──
async function generateChange() {
    const amount = document.getElementById('amount-input').value;
    const currency = document.getElementById('currency-select').value;
    const mode = document.querySelector('.mode-btn.active').dataset.mode;

    if (!amount || amount <= 0) {
        alert("Please enter a valid amount.");
        return;
    }

    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ amount, currency, mode })
        });

        const result = await response.json();
        if (result.error) {
            alert(result.error);
        } else {
            displayResults(result);
        }
    } catch (err) {
        alert("Server error. Check if Flask is running.");
    }
}

function displayResults(data) {
    const container = document.getElementById('results-container');
    const list = document.getElementById('solutions-list');
    
    container.classList.remove('hidden');
    list.innerHTML = '';

    data.solutions.forEach((sol, index) => {
        const card = document.createElement('div');
        card.className = 'solution-card';
        card.innerHTML = `
            <div class="card-header">
                <h4>Combination #${index + 1}</h4>
                <span class="score">Score: ${sol.score}</span>
            </div>
            <div class="coin-grid">
                ${Object.entries(sol.combination).map(([val, count]) => `
                    <div class="result-item">
                        <strong>${data.symbol}${val}</strong> x ${count}
                    </div>
                `).join('')}
            </div>
        `;
        list.appendChild(card);
    });
}