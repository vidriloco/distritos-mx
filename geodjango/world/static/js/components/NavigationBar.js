// NavigationBar component - Reusable navigation bar
function NavigationBar({ backgroundColor = "rgba(255, 255, 255, 0.95)" }) {
    const handleExplorarClick = () => {
        if (window.navigate) {
            window.navigate('/explorar');
        } else {
            window.location.href = '/explorar';
        }
    };
    
    const handleNegociosClick = () => {
        if (window.navigate) {
            window.navigate('/negocios');
        } else {
            window.location.href = '/negocios';
        }
    };
    
    const handleAcercaDeClick = () => {
        if (window.navigate) {
            window.navigate('/acerca-de');
        } else {
            window.location.href = '/acerca-de';
        }
    };
    
    return (
        <nav className="navigation-bar">
            <div 
                className="nav-content"
                style={{ 
                    '--nav-background-color': backgroundColor
                }}
            >
                <div className="nav-logo">
                    <img 
                        src="/static/images/distritos-mx-logo.png" 
                        alt="Distrito MX Logo" 
                        className="logo-image"
                        onError={(e) => {
                            // Fallback to text if image fails to load
                            e.target.style.display = 'none';
                            e.target.nextSibling.style.display = 'block';
                        }}
                    />
                </div>
                
                <div className="nav-actions">
                    <button 
                        className="nav-button"
                        onClick={handleExplorarClick}
                        style={{ color: '#fff' }}
                    >
                        Explorar
                    </button>
                    <button 
                        className="nav-button"
                        onClick={handleNegociosClick}
                        style={{ color: '#fff' }}
                    >
                        Negocios
                    </button>
                </div>
            </div>
        </nav>
    );
}

// Make the component available globally
window.NavigationBar = NavigationBar; 