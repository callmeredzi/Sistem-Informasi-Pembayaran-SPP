// Dashboard Chart - Bendahara
document.addEventListener('DOMContentLoaded', function() {
    console.log('=== DASHBOARD JAVASCRIPT LOADED ===');
    
    // Check if Chart.js is loaded and chart canvas exists
    if (typeof Chart !== 'undefined' && document.getElementById('paymentChart')) {
        console.log('Chart.js and canvas found');
        
        // Chart for daily payments
        const ctx = document.getElementById('paymentChart').getContext('2d');
        
        // Get data from Django backend with debugging
        const chartLabels = window.chartData ? window.chartData.labels : ['26/08', '27/08', '28/08', '29/08', '30/08', '31/08', '01/09'];
        const chartDataValues = window.chartData ? window.chartData.data : [0, 0, 0, 0, 0, 0, 0];
        
        console.log('Final labels used:', chartLabels);
        console.log('Final data used:', chartDataValues);
        
        const paymentChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: chartLabels,
                datasets: [{
                    label: 'Total pembayaran masuk per hari (Jutaan)',
                    data: chartDataValues,
                    backgroundColor: '#3498db',
                    borderColor: '#3498db',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return value + ' M';
                            }
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Tanggal'
                        }
                    }
                },
                plugins: {
                    title: {
                        display: true,
                        text: 'Grafik Pembayaran SPP 7 Hari Terakhir'
                    },
                    legend: {
                        display: true
                    }
                }
            }
        });
        
        console.log('Chart created successfully');
    } else {
        console.log('Chart.js not loaded or canvas not found');
        if (typeof Chart === 'undefined') {
            console.log('Chart.js library missing');
        }
        if (!document.getElementById('paymentChart')) {
            console.log('paymentChart canvas not found');
        }
    }
});
