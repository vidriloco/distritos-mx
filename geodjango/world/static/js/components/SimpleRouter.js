// Simple custom router implementation
function SimpleRouter() {
    const [currentPath, setCurrentPath] = React.useState(window.location.pathname);
    
    // Track initial page load events
    React.useEffect(() => {
        if (window.analyticsService) {
            const path = window.location.pathname;
            if (path === '/explorar' || path === '/explorar/') {
                window.analyticsService.track('EXPLORE_VISITED', {
                    page_path: path,
                    navigation_type: 'initial_load'
                });
            } else if (path.startsWith('/negocios')) {
                window.analyticsService.track('BUSINESS_VISITED', {
                    page_path: path,
                    navigation_type: 'initial_load'
                });
            } else if (path === '/transporte') {
                window.analyticsService.track('TRANSPORT_VISITED', {
                    page_path: path,
                    navigation_type: 'initial_load'
                });
            }
        }
    }, []);
    
    // Listen for browser back/forward buttons
    React.useEffect(() => {
        const handlePopState = () => {
            const newPath = window.location.pathname;
            setCurrentPath(newPath);
            
            // Update SEO tags for the new route
            if (window.updatePageSEO) {
                window.updatePageSEO(newPath);
            }
            
            // Track navigation events for back/forward
            if (window.analyticsService) {
                            if (newPath === '/explorar' || newPath === '/explorar/') {
                window.analyticsService.track('EXPLORE_VISITED', {
                    page_path: newPath,
                    navigation_type: 'browser_navigation',
                    previous_path: currentPath
                });
            } else if (newPath.startsWith('/negocios')) {
                window.analyticsService.track('BUSINESS_VISITED', {
                    page_path: newPath,
                    navigation_type: 'browser_navigation',
                    previous_path: currentPath
                });
            } else if (newPath === '/transporte') {
                window.analyticsService.track('TRANSPORT_VISITED', {
                    page_path: newPath,
                    navigation_type: 'browser_navigation',
                    previous_path: currentPath
                });
            }
            }
        };
        
        window.addEventListener('popstate', handlePopState);
        return () => window.removeEventListener('popstate', handlePopState);
    }, [currentPath]);
    
    // Function to navigate programmatically
    const navigate = (path) => {
        window.history.pushState({}, '', path);
        setCurrentPath(path);
        
        // Update SEO tags for the new route
        if (window.updatePageSEO) {
            window.updatePageSEO(path);
        }
        
        // Track navigation events
        if (window.analyticsService) {
            if (path === '/explorar' || path === '/explorar/') {
                window.analyticsService.track('EXPLORE_VISITED', {
                    page_path: path,
                    navigation_type: 'programmatic',
                    previous_path: currentPath
                });
            } else if (path.startsWith('/negocios')) {
                window.analyticsService.track('BUSINESS_VISITED', {
                    page_path: path,
                    navigation_type: 'programmatic',
                    previous_path: currentPath
                });
            } else if (path === '/transporte') {
                window.analyticsService.track('TRANSPORT_VISITED', {
                    page_path: path,
                    navigation_type: 'programmatic',
                    previous_path: currentPath
                });
            }
        }
        
        // Trigger custom event for components that need to know about navigation
        window.dispatchEvent(new CustomEvent('pathchange', { detail: { path } }));
    };
    
    // Make navigate available globally
    window.navigate = navigate;
    // Render based on current path
    if (currentPath === '/explorar') {
        return <ExplorePageWelcomeIntro />;
    } else if (currentPath.startsWith('/negocios')) {
        return <BusinessPageWelcomeIntro />;
    } else if (currentPath === '/transporte') {
        return <TransportPageWelcomeIntro />;
    } else if (currentPath === '/vivienda') {
        return <HomePage initialStateIndex={1} showCatchLead={true} />;
    } else if (currentPath === '/acerca-de') {
        return <div className="acerca-de-page">
            <NavigationBar />
            <div className="acerca-de-content">
                <h1>Acerca de Distrito MX</h1>
                <p>Información sobre el proyecto...</p>
                <button onClick={() => navigate('/')}>Volver al inicio</button>
            </div>
        </div>;
    } else {
        return <HomePage />;
    }
}

// Make the component available globally
window.SimpleRouter = SimpleRouter; 