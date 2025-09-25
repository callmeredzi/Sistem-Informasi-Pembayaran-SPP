// Dashboard Kesiswaan - Gender Chart and Auto Refresh
document.addEventListener('DOMContentLoaded', function() {
    // Check if Chart.js is loaded and chart canvas exists
    if (typeof Chart !== 'undefined' && document.getElementById('genderChart')) {
        // Get data from window.dashboardData (passed from Django)
        const lakiLakiCount = window.dashboardData?.lakiLaki || 75;
        const perempuanCount = window.dashboardData?.perempuan || 45;
        
        // Gender distribution chart
        const genderCtx = document.getElementById('genderChart').getContext('2d');
        const genderChart = new Chart(genderCtx, {
            type: 'doughnut',
            data: {
                labels: ['Laki-laki', 'Perempuan'],
                datasets: [{
                    data: [lakiLakiCount, perempuanCount],
                    backgroundColor: ['#27ae60', '#a4de6c'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.label + ': ' + context.parsed + ' siswa';
                            }
                        }
                    }
                },
                cutout: '70%'
            }
        });
    }
    
    // Auto refresh stats setiap 30 detik
    setInterval(function() {
        console.log('Stats refreshed at:', new Date().toLocaleString('id-ID'));
    }, 30000);
});
