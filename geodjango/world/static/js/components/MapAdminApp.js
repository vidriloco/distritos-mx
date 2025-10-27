// Constants for indicator names
const INDICATOR_NAMES = {
    'population': 'Población',
    'companies': 'Empresas', 
    'jobs': 'Trabajos',
    'education': 'Educación',
    'health': 'Salud',
    'provision': 'Comercio',
    'leisure': 'Ocio',
    'housing': 'Vivienda',
    'cars': 'Autos',
    'bikes': 'Bicis',
    'motorcycles': 'Motos',
    // Crime indicators - these will be dynamically mapped based on year
    'thefts': 'Robos en transporte público',
    'sexual_assault': 'Delitos sexuales',
    'house_thefts': 'Robos a casa habitación',
    'business_thefts': 'Robos a negocios',
    // Airbnb indicators
    'airbnb_listings': 'Número de Airbnbs',
    'airbnb_listings_price': 'Suma de precios',
    'airbnb_listings_price_average': 'Precio promedio',
    'airbnb_listings_full_house': 'Casas completas',
    'airbnb_listings_full_house_price': 'Suma precios casas completas',
    'airbnb_listings_full_house_price_average': 'Precio promedio casas completas',
    'airbnb_listings_private_room': 'Habitaciones privadas',
    'airbnb_listings_private_room_price': 'Suma precios habitaciones privadas',
    'airbnb_listings_private_room_price_average': 'Precio promedio habitaciones privadas',
    'airbnb_listings_shared_room': 'Habitaciones compartidas',
    'airbnb_listings_shared_room_price': 'Suma precios habitaciones compartidas',
    'airbnb_listings_shared_room_price_average': 'Precio promedio habitaciones compartidas',
    'airbnb_listings_entire_hotel': 'Habitaciones de hotel',
    'airbnb_listings_entire_hotel_price': 'Suma precios habitaciones de hotel',
    'airbnb_listings_entire_hotel_price_average': 'Precio promedio habitaciones de hotel',
    // Movilidad indicators
    'ecobici_stations': 'Estaciones Ecobici',
    'cablebus_stations': 'Estaciones Cablebús',
    'metro_stations': 'Estaciones Metro',
    'metrobus_stations': 'Estaciones Metrobús',
    'rtp_stations': 'Estaciones RTP',
    'concesionados_stations': 'Estaciones Concesionados',
    'tren_interurbano_stations': 'Estaciones Tren Interurbano',
    'tren_suburbano_stations': 'Estaciones Tren Suburbano',
    'mexibus_stations': 'Estaciones Mexibús',
    'mexicable_stations': 'Estaciones Mexicable',
    'tren_ligero_stations': 'Estaciones Tren Ligero'
};

// Helper function to get indicator display name
const getIndicatorDisplayName = (indicatorProperty) => {
    // Handle crime indicators with year suffixes (e.g., "thefts_2022" -> "thefts")
    let indicatorName = INDICATOR_NAMES[indicatorProperty];
    if (!indicatorName && indicatorProperty.includes('_')) {
        // Split by underscore and check if the last part is a year (4 digits)
        const parts = indicatorProperty.split('_');
        const lastPart = parts[parts.length - 1];
        
        if (/^\d{4}$/.test(lastPart)) {
            // Last part is a year, so the base indicator is everything before it
            const baseIndicator = parts.slice(0, -1).join('_');
            indicatorName = INDICATOR_NAMES[baseIndicator];
        }
    }
    
    // Fallback to the original indicator name if not found
    return indicatorName || indicatorProperty;
};

// Helper function to generate popup content
const generatePopupContent = (agebInfo, selectedIndicator, address = null, geographicUnit = 'ageb') => {
    // Get the appropriate message based on geographic unit type
    const getUnitMessage = (unit) => {
        switch(unit) {
            case 'neighbourhood':
                return 'Selecciona una capa para ver detalles de esta colonia.';
            case 'municipality':
                return 'Selecciona una capa para ver detalles de este municipio.';
            case 'ageb':
            default:
                return 'Selecciona una capa para ver detalles de este AGEB.';
        }
    };

    // Get the appropriate address based on geographic unit type
    const getAddress = (unit, properties, geocodedAddress) => {
        if (unit === 'neighbourhood') {
            // For neighbourhood, compose address from neighbourhood_name and municipality_name properties
            const neighbourhoodName = properties.neighbourhood_name || '';
            const municipalityName = properties.municipality_name || '';
            
            if (neighbourhoodName && municipalityName) {
                return `${neighbourhoodName}, ${municipalityName}`;
            } else if (neighbourhoodName) {
                return neighbourhoodName;
            } else if (municipalityName) {
                return municipalityName;
            } else {
                return geocodedAddress || 'Dirección no disponible';
            }
        } else {
            // For other units (ageb, municipality), use the geocoded address
            return geocodedAddress;
        }
    };

    let popupContent = `
        <div class="theme-aware-popup">
            <strong>${getUnitMessage(geographicUnit)}</strong><br>
        </div>
    `;

    if (selectedIndicator) {
        const indicatorValue = agebInfo[selectedIndicator] || 0;
        const indicatorName = getIndicatorDisplayName(selectedIndicator);

        // Format value based on indicator type
        const formatValue = (value, property) => {
            // Check if it's a count indicator (not a price indicator)
            const countIndicators = [
                'airbnb_listings',
                'airbnb_listings_full_house',
                'airbnb_listings_private_room',
                'airbnb_listings_shared_room',
                'airbnb_listings_entire_hotel'
            ];
            
            if (countIndicators.includes(property)) {
                // For number of listings, just use regular formatting
                return value.toLocaleString();
            } else if (property.includes('airbnb_listings') && (property.includes('price') || property.includes('average'))) {
                // For price indicators, format as Mexican pesos with explicit MXN suffix
                const formattedValue = new Intl.NumberFormat('es-MX', {
                    style: 'currency',
                    currency: 'MXN',
                    minimumFractionDigits: 0,
                    maximumFractionDigits: 0
                }).format(value);
                // Ensure MXN suffix is present
                return formattedValue.includes('MXN') ? formattedValue : `${formattedValue} MXN`;
            } else {
                // For other indicators, use regular formatting
                return value.toLocaleString();
            }
        };

        // Get the appropriate address for this geographic unit
        const displayAddress = getAddress(geographicUnit, agebInfo, address);

        popupContent = `
            <div class="theme-aware-popup">
                <div class="popup-value" style="font-size: 2em; font-weight: bold; margin-bottom: 4px;">
                    ${formatValue(indicatorValue, selectedIndicator)}
                </div>
                <div class="popup-label" style="margin-bottom: 8px;">
                    ${indicatorName}
                </div>
                ${displayAddress ? `
                    <hr class="popup-divider" style="margin: 8px 0; border: none; border-top: 1px solid var(--color-border-light);">
                    <div class="popup-address" style="font-size: 0.9em;">
                        ${displayAddress}
                    </div>
                    <div class="popup-unit-type" style="font-size: 0.7em; font-weight: bold; text-transform: uppercase; margin-top: 4px;">
                        ${geographicUnit === 'neighbourhood' ? 'COLONIA / BARRIO' : 'AGEB'}
                    </div>
                ` : ''}
            </div>
        `;
    }
    
    return popupContent;
};

function MapAdminApp({ onHelpClick, hideVerticalPanel = false, hideLoadingModal = false }) {
    const mapContainer = React.useRef(null);
    const map = React.useRef(null);
    const [selectedStation, setSelectedStation] = React.useState(null);
    const [indicatorsVisible, setIndicatorsVisible] = React.useState(false);
    const [transportSystemsVisible, setTransportSystemsVisible] = React.useState(false);
    const [selectedRadius, setSelectedRadius] = React.useState(300);
    const currentRadiusRef = React.useRef(300);
    const [intersectingFeatures, setIntersectingFeatures] = React.useState([]);
    const [hoveredFeature, setHoveredFeature] = React.useState(null);
    const [selectedIndicator, setSelectedIndicator] = React.useState(null);
    const selectedIndicatorRef = React.useRef(null);
    const circleMarkerRef = React.useRef(null);
    const [markerCoordinates, setMarkerCoordinates] = React.useState(null);
    const popupRef = React.useRef(null);
    const [isMobile, setIsMobile] = React.useState(false);

    // Handle mobile detection
    React.useEffect(() => {
        const mediaQuery = window.matchMedia("only screen and (max-width: 767px)");
        const handleMediaChange = (e) => setIsMobile(e.matches);
        
        // Set initial value
        setIsMobile(mediaQuery.matches);
        
        // Add listener for changes
        if (mediaQuery.addListener) {
            mediaQuery.addListener(handleMediaChange);
        } else {
            mediaQuery.addEventListener('change', handleMediaChange);
        }
        
        // Cleanup
        return () => {
            if (mediaQuery.removeListener) {
                mediaQuery.removeListener(handleMediaChange);
            } else {
                mediaQuery.removeEventListener('change', handleMediaChange);
            }
        };
    }, []);
    
    // State for crime year selection
    const [selectedYearCrime, setSelectedYearCrime] = React.useState(2022);
    
    // Theme state
    const [currentTheme, setCurrentTheme] = React.useState('default');
    const [availableThemes, setAvailableThemes] = React.useState([]);
    
    // Check if we're on the negocios route to prevent loading indicators data
    const isNegociosRoute = window.location.pathname === '/negocios' || window.location.pathname === '/negocios/stats' || window.location.pathname === '/negocios/review';
    
    // Use the custom hook for territory data
    const { indicatorsData, indicatorsLoading, indicatorsError, downloadProgress, fetchIndicatorsData } = useTerritoryData(!isNegociosRoute);
    
    // Initialize theme system
    React.useEffect(() => {
        if (window.ThemeManager) {
            setCurrentTheme(window.ThemeManager.getCurrentTheme());
            setAvailableThemes(window.ThemeManager.getAvailableThemes());
            
            // Listen for theme changes
            const handleThemeChange = (event) => {
                setCurrentTheme(event.detail.theme);
            };
            
            window.addEventListener('themeChanged', handleThemeChange);
            
            return () => {
                window.removeEventListener('themeChanged', handleThemeChange);
            };
        }
    }, []);
    
    // Theme change handler
    const handleThemeChange = (themeName) => {
        if (window.ThemeManager) {
            window.ThemeManager.applyTheme(themeName);
        }
    };
    
    // State for floating actions component
    const [showFloatingActions, setShowFloatingActions] = React.useState(false);
    const [geocodedAddress, setGeocodedAddress] = React.useState('');
    const [isGeocoding, setIsGeocoding] = React.useState(false);
    
    // State for scope analysis
    const [scopeAnalysis, setScopeAnalysis] = React.useState(null);
    
    // State for selected geozone (AGEB, neighborhood, municipality)
    const [selectedGeozone, setSelectedGeozone] = React.useState(null);
    
    // State to track when we're clearing indicator due to section closure
    const [isClearingDueToSectionClose, setIsClearingDueToSectionClose] = React.useState(false);
    
    // Single marker reference
    const tappedMarkerRef = React.useRef(null);
    
    // Reference to LineDetailsPanel to access marker removal
    const lineDetailsPanelRef = React.useRef(null);
    
    // Reference to GeozoneDetailsPanel
    const geozoneDetailsPanelRef = React.useRef(null);
    
    // Keep ref in sync with state
    React.useEffect(() => {
        selectedIndicatorRef.current = selectedIndicator;
    }, [selectedIndicator]);
    
    // URL handling functions
    const updateURL = (geozoneId = null) => {
        const url = new URL(window.location);
        if (geozoneId) {
            url.searchParams.set('geozone', geozoneId);
        } else {
            url.searchParams.delete('geozone');
        }
        window.history.pushState({}, '', url);
    };
    
    const getGeozoneFromURL = () => {
        const url = new URL(window.location);
        return url.searchParams.get('geozone');
    };
    
    const handleGeozoneSelect = (geozone) => {

        setSelectedGeozone(geozone);
        updateURL(geozone.id || geozone.properties.cvegeo || geozone.properties.cve_ageb);
        
        // Hide all other panels
        setIndicatorsVisible(false);
        setTransportSystemsVisible(false);
        setSelectedLine(null);
        setSelectedStation(null);
        setShowFloatingActions(false);
        setScopeAnalysis(null);
        
        // Remove all analysis layers except AGEBs if they already exist
        removeAllAnalysisLayersExceptAgebs();
        
        // Display the appropriate layer based on geozone type
        if (geozone.type === 'ageb' && indicatorsData && indicatorsData.features) {
            const agebsLayerExists = map.current.getLayer('agebs-layer');
            
            // Only add AGEBs layer if it doesn't already exist
            if (!agebsLayerExists) {
                addAgebsToMap(indicatorsData, 'ageb');
                // Wait longer for the layers to be fully added
                setTimeout(() => {
                    highlightSelectedGeozone(geozone);
                }, 500);
            } else {
                // If AGEBs layer already exists, just update the source data
                const agebsSource = map.current.getSource('agebs-source');
                if (agebsSource) {
                    // Add unique IDs to features if they don't have them
                    const processedData = {
                        ...indicatorsData,
                        features: indicatorsData.features.map((feature, index) => ({
                            ...feature,
                            id: feature.id || `ageb-${index}`
                        }))
                    };
                    agebsSource.setData(processedData);
                }
                // Highlight immediately since layers already exist
                highlightSelectedGeozone(geozone);
            }
        }
        
        // Center map on the geozone using turf.center for better accuracy
        if (map.current && geozone.geometry) {
            try {
                // Use turf.center to get the centroid of the feature
                const centerPoint = turf.center(geozone);
                const center = centerPoint.geometry.coordinates;
                
                // Fly to the center with appropriate zoom
                map.current.flyTo({
                    center: center,
                    zoom: 15,
                    duration: 1000
                });
                
            } catch (error) {
                // Fallback to bounds if centroid fails
                try {
                    const bounds = new mapboxgl.LngLatBounds();
                    if (geozone.geometry.type === 'Polygon') {
                        geozone.geometry.coordinates[0].forEach(coord => {
                            bounds.extend(coord);
                        });
                    } else if (geozone.geometry.type === 'MultiPolygon') {
                        geozone.geometry.coordinates.forEach(polygon => {
                            polygon[0].forEach(coord => {
                                bounds.extend(coord);
                            });
                        });
                    }
                    
                    map.current.fitBounds(bounds, {
                        padding: { top: 50, bottom: 50, left: 50, right: 50 },
                        duration: 1000
                    });
                } catch (boundsError) {
                    console.error('Error using bounds fallback:', boundsError);
                }
            }
        }
    };
    
    const handleGeozoneClose = () => {
        setSelectedGeozone(null);
        updateURL(); // Remove geozone from URL
        
        // Show default panels
        setIndicatorsVisible(false);
        setTransportSystemsVisible(false);
        setSelectedLine(null);
        setSelectedStation(null);
        setShowFloatingActions(false);
        setScopeAnalysis(null);
        
        // Remove all analysis layers including the selected geozone highlight
        removeAllAnalysisLayers();
        
        // Remove the selected geozone highlight specifically
        if (map.current && map.current.getLayer('selected-geozone-highlight')) {
            map.current.removeLayer('selected-geozone-highlight');
        }
        if (map.current && map.current.getSource('selected-geozone-highlight')) {
            map.current.removeSource('selected-geozone-highlight');
        }
    };
    
    // Handle browser back/forward buttons
    React.useEffect(() => {
        const handlePopState = () => {
            const geozoneId = getGeozoneFromURL();
            if (!geozoneId) {
                handleGeozoneClose();
            } else {
                // Find the geozone in the indicators data
                if (indicatorsData && indicatorsData.features) {
                    const geozone = indicatorsData.features.find(feature => 
                        feature.id === geozoneId || 
                        feature.properties.cvegeo === geozoneId ||
                        feature.properties.cve_ageb === geozoneId
                    );
                    if (geozone) {
                        // Add type property to identify as AGEB
                        const geozoneWithType = {
                            ...geozone,
                            type: 'ageb'
                        };
                        // Add a small delay to ensure map is ready
                        setTimeout(() => {
                            handleGeozoneSelect(geozoneWithType);
                        }, 200);
                    }
                }
            }
        };
        
        window.addEventListener('popstate', handlePopState);
        return () => window.removeEventListener('popstate', handlePopState);
    }, [indicatorsData]);
    
    // Initialize geozone from URL on component mount
    React.useEffect(() => {
        const geozoneId = getGeozoneFromURL();
        if (geozoneId && indicatorsData && indicatorsData.features) {
            const geozone = indicatorsData.features.find(feature => 
                feature.id === geozoneId || 
                feature.properties.cvegeo === geozoneId ||
                feature.properties.cve_ageb === geozoneId
            );
            if (geozone) {
                // Add type property to identify as AGEB
                const geozoneWithType = {
                    ...geozone,
                    type: 'ageb'
                };
                // Add a small delay to ensure map is ready
                setTimeout(() => {
                    handleGeozoneSelect(geozoneWithType);
                }, 200);
            }
        }
    }, [indicatorsData]);
    
    // Handle indicators panel visibility changes
    React.useEffect(() => {
        if (!indicatorsVisible) {
            setSelectedIndicator(null);
            // Remove intersecting polygons layer when indicators panel is dismissed
            if (map.current && map.current.getLayer('intersecting-polygons-layer')) {
                map.current.removeLayer('intersecting-polygons-layer');
            }
            if (map.current && map.current.getSource('intersecting-polygons-source')) {
                map.current.removeSource('intersecting-polygons-source');
            }
            // Clear intersecting features state
            setIntersectingFeatures([]);
        }
    }, [indicatorsVisible]);
    
    // Update intersecting polygons when selectedIndicator changes
    React.useEffect(() => {
        if (indicatorsVisible && selectedIndicator && map.current && !isClearingDueToSectionClose) {
            // Use marker coordinates if they exist, otherwise use map center
            const position = markerCoordinates || [map.current.getCenter().lng, map.current.getCenter().lat];
            const circle = turf.circle(position, currentRadiusRef.current, {
                steps: 64,
                units: 'meters'
            });

            drawIntersectingPolygons(circle);
        }
        
        // Reset the clearing flag after handling the change
        if (isClearingDueToSectionClose) {
            setIsClearingDueToSectionClose(false);
        }
    }, [selectedIndicator, indicatorsVisible, markerCoordinates, isClearingDueToSectionClose]);
        
    const [showSearchDialog, setShowSearchDialog] = React.useState(false);
    const [selectedLine, setSelectedLine] = React.useState(null);
    const [isLayerPanelCollapsed, setIsLayerPanelCollapsed] = React.useState(false);
    const [isochronasVisible, setIsochronasVisible] = React.useState(false);

    React.useEffect(() => {
        if (!mapContainer.current) return;

        mapboxgl.accessToken = 'pk.eyJ1Ijoidmlkcmlsb2NvIiwiYSI6Ik1QRzIwZmcifQ.BzdjvFURAZ8uJ6kNovrrDA';
        
        map.current = new mapboxgl.Map({
            container: mapContainer.current,
            style: 'mapbox://styles/vidriloco/cm9pfw0i4013h01qu0m3d7c22',
            center: [-99.1332, 19.4326],
            zoom: 11
        });

        // Expose map instance globally for other components to access
        window.map = map.current;

        return () => {
            if (map.current) {
                map.current.remove();
            }
            // Cleanup marker
            if (tappedMarkerRef.current) {
                tappedMarkerRef.current.remove();
                tappedMarkerRef.current = null;
            }
        };
    }, []);

    const handleRadiusChange = (radius) => {
        setSelectedRadius(radius);
        currentRadiusRef.current = radius;
        
        // If there's an existing marker, use its position
        if (circleMarkerRef.current) {
            const markerPos = circleMarkerRef.current.getLngLat();
            drawCircle(radius, [markerPos.lng, markerPos.lat]);
        } else {
            // No marker exists, use map center and create a new marker
            drawCircle(radius);
            addMarkerToCircleAndZoom();
        }
    };

    const drawCircle = (radius, center) => {
        if (!map.current) return;

        // Remove existing circle layer and source if they exist
        if (map.current.getLayer('isochrone-circle-layer')) {
            map.current.removeLayer('isochrone-circle-layer');
        }
        if (map.current.getLayer('isochrone-circle-outline')) {
            map.current.removeLayer('isochrone-circle-outline');
        }
        if (map.current.getSource('isochrone-circle-source')) {
            map.current.removeSource('isochrone-circle-source');
        }

        // Use provided center or map center
        const position = center || [map.current.getCenter().lng, map.current.getCenter().lat];
        const circle = turf.circle(position, radius, {
            steps: 64,
            units: 'meters'
        });

        // Add the circle source
        map.current.addSource('isochrone-circle-source', {
            type: 'geojson',
            data: circle
        });

        // Add fill layer for the circle
        map.current.addLayer({
            id: 'isochrone-circle-layer',
            type: 'fill',
            source: 'isochrone-circle-source',
            paint: {
                'fill-color': '#FFA500',
                'fill-opacity': 0.2
            }
        });

        // Add outline layer for the circle
        map.current.addLayer({
            id: 'isochrone-circle-outline',
            type: 'line',
            source: 'isochrone-circle-source',
            paint: {
                'line-color': '#FFA500',
                'line-width': 2,
                'line-opacity': 0.8
            }
        });

        drawIntersectingPolygons(circle);
    };

    const handleMarkerChange = (newPos) => {
        if (!map.current) return;
        
        // Update marker coordinates state
        setMarkerCoordinates([newPos.lng, newPos.lat]);
        
        // Create a new circle at the new position
        const circle = turf.circle([newPos.lng, newPos.lat], currentRadiusRef.current, {
            steps: 64,
            units: 'meters'
        });
        
        // Update the circle source
        if (map.current.getSource('isochrone-circle-source')) {
            map.current.getSource('isochrone-circle-source').setData(circle);
        }
        
        // Only update intersecting polygons if we're in isochrones mode
        if (scopeAnalysis === 'isochrones') {
            // Remove existing layers before drawing new ones
            if (map.current.getLayer('intersecting-polygons-layer')) {
                map.current.removeLayer('intersecting-polygons-layer');
            }
            if (map.current.getSource('intersecting-polygons-source')) {
                map.current.removeSource('intersecting-polygons-source');
            }
            
            // Draw new intersecting polygons
            drawIntersectingPolygons(circle);
        }
    };

    const addMarkerToCircleAndZoom = () => {
        if (!map.current) return;
        
        // Remove existing marker if it exists
        if (circleMarkerRef.current) {
            circleMarkerRef.current.remove();
        }
        
        const circle = map.current.getSource('isochrone-circle-source')._data;
        
        // Get the center coordinates of the circle using turf.center
        const centerPoint = turf.center(circle);
        const center = centerPoint.geometry.coordinates;
        
        // Update marker coordinates state
        setMarkerCoordinates(center);
        
        // Create a new marker
        const marker = new mapboxgl.Marker({
            color: '#FFA500',
            draggable: true
        })
        .setLngLat(center)
        .addTo(map.current);
        
        // Store marker reference
        circleMarkerRef.current = marker;
        
        // Add drag end event listener
        marker.on('dragend', () => {
            const newPos = marker.getLngLat();
            handleMarkerChange(newPos);
        });

        // Center and zoom the map to the marker's position
        map.current.flyTo({
            center: center,
            zoom: 15,
            duration: 1000
        });
    };

    // Transport system management is now handled by TransportSystemsPanel

    const handleLineSelect = (lineInfo) => {
        setSelectedLine(lineInfo);
        setIsLayerPanelCollapsed(true);
    };

    const handleCloseLineInfo = () => {
        // Remove station marker when closing line details
        if (window.removeStationMarker) {
            window.removeStationMarker();
        }
        setSelectedLine(null);
        // Restore layer panel visibility (Capas de Información)
        setIsLayerPanelCollapsed(false);
        // Transport layer visibility is now handled by TransportSystemsPanel
    };

    // Station details are now handled by TransportSystemsPanel

    const handleCloseStationDetails = () => {
        setSelectedStation(null);
        // Don't change layer panel visibility - let it stay as is
        // setIsLayerPanelCollapsed(false);
        // Do NOT change map visibility - keep current visibility state
    };

    // Function to get geocoded address from coordinates
    const getGeocodedAddress = async (lngLat) => {
        try {
            setIsGeocoding(true);
            const response = await fetch(
                `https://api.mapbox.com/geocoding/v5/mapbox.places/${lngLat.lng},${lngLat.lat}.json?access_token=${mapboxgl.accessToken}&types=address,poi,neighborhood,place&language=es`
            );
            
            if (!response.ok) {
                throw new Error('Geocoding request failed');
            }
            
            const data = await response.json();
            
            if (data.features && data.features.length > 0) {
                const feature = data.features[0];
                setGeocodedAddress(feature.place_name_es || feature.place_name);
            } else {
                setGeocodedAddress('Dirección no disponible');
            }
        } catch (error) {
            console.error('Error geocoding address:', error);
            setGeocodedAddress('Error al obtener dirección');
        } finally {
            setIsGeocoding(false);
        }
    };

    // Handler for floating action button clicks
    const handleElementAnalysisClick = (action) => {
        
        // If action is null, remove all analysis layers and clean up
        if (action === null) {
            removeAllAnalysisLayers();
            setScopeAnalysis(null);
            setIntersectingFeatures([]);
            return;
        }
        
        // Remove all existing analysis layers before adding the new one
        removeAllAnalysisLayers();
        
        // Set scope analysis based on action
        switch (action) {
            case 'hexbin':
                setScopeAnalysis('hexbin');
                // Add hexbin layer here when implemented
                break;
            case 'agebs':
                setScopeAnalysis('agebs');
                
                // Check if indicatorsData is available and add to map
                if (indicatorsData && indicatorsData.features) {
                    addAgebsToMap(indicatorsData, 'ageb');
                } else {
                    alert('Los datos de AGEBs aún se están cargando. Por favor espere un momento.');
                }
                break;
            case 'neighborhood':
                setScopeAnalysis('neighbourhood');
                
                // Fetch neighborhood data
                fetchIndicatorsData('neighbourhood').then(() => {
                    // After fetching, check if indicatorsData is available and add to map
                    if (indicatorsData && indicatorsData.features) {
                        addAgebsToMap(indicatorsData, 'neighbourhood');
                    } else {
                        alert('Los datos de colonias aún se están cargando. Por favor espere un momento.');
                    }
                }).catch(error => {
                    console.error('Error fetching neighborhood data:', error);
                    alert('Error al cargar los datos de colonias.');
                });
                break;
            case 'polygon':
                setScopeAnalysis('polygon');
                break;
            case 'isochrones':
                setScopeAnalysis('isochrones');
                handleRadiusChange(selectedRadius);
                break;
            default:
                console.log('Unknown action:', action);
        }
    };

    // Function to remove specific AGEB layers while keeping hover and boundary effects
    const removeAgebDataLayers = () => {
        if (!map.current || !map.current.isStyleLoaded()) return;

        try {
            // Remove only the data visualization layers
            if (map.current.getLayer('intersecting-polygons-layer')) {
                map.current.removeLayer('intersecting-polygons-layer');
            }
            if (map.current.getSource('intersecting-polygons-source')) {
                map.current.removeSource('intersecting-polygons-source');
            }
        } catch (error) {
            console.error('Error removing AGEB data layers:', error);
        }
    };

    // Function to remove all analysis layers from the map
    const removeAllAnalysisLayers = () => {
        if (!map.current || !map.current.isStyleLoaded()) {
            return;
        }

        try {
            // Remove popup
            removePopup();

            // Comprehensive list of all possible layers and sources
            const allLayers = [
                // Isochrone layers
                'isochrone-circle-layer',
                'isochrone-circle-outline',
                'intersecting-polygons-layer',
                // AGEBs layers
                'agebs-layer',
                'agebs-hover-detection',
                'agebs-hover-layer',
                // Selected geozone highlight
                'selected-geozone-highlight',
                // Any additional analysis layers
                'hexbin-layer',
                'neighborhood-layer',
                'custom-polygon-layer'
            ];
            
            const allSources = [
                // Isochrone sources
                'isochrone-circle-source',
                'intersecting-polygons-source',
                // AGEBs sources
                'agebs-source',
                'agebs-hover-source',
                // Selected geozone highlight source
                'selected-geozone-highlight',
                // Any additional analysis sources
                'hexbin-source',
                'neighborhood-source',
                'custom-polygon-source'
            ];

            // Remove all event listeners
            if (map.current.listeners) {
                Object.entries(map.current.listeners).forEach(([key, listener]) => {
                    const [event, layer] = key.split('-');
                    if (layer && map.current.getLayer(layer)) {
                        map.current.off(event, layer, listener);
                    }
                });
                map.current.listeners = {};
            }

            // Remove all layers first
            allLayers.forEach(layerId => {
                if (map.current.getLayer(layerId)) {
                    map.current.removeLayer(layerId);
                }
            });

            // Then remove all sources
            allSources.forEach(sourceId => {
                if (map.current.getSource(sourceId)) {
                    map.current.removeSource(sourceId);
                }
            });

            // Remove marker and reset coordinates
            if (circleMarkerRef.current) {
                circleMarkerRef.current.remove();
                circleMarkerRef.current = null;
                setMarkerCoordinates(null);
            }

            // Reset all related states
            setIntersectingFeatures([]);
            setHoveredFeature(null);
            
            // Remove any remaining mouse events
            map.current.getCanvas().style.cursor = '';
            
        } catch (error) {
            console.error('Error removing analysis layers from map:', error);
        }
    };

    // Function to remove all analysis layers except AGEBs layers
    const removeAllAnalysisLayersExceptAgebs = () => {
        
        if (!map.current || !map.current.isStyleLoaded()) {
            return;
        }

        try {
            
            // Remove popup
            removePopup();

            // List of layers to remove (excluding AGEBs layers)
            const layersToRemove = [
                // Isochrone layers
                'isochrone-circle-layer',
                'isochrone-circle-outline',
                'intersecting-polygons-layer',
                // Selected geozone highlight (will be recreated)
                'selected-geozone-highlight',
                // Any additional analysis layers
                'hexbin-layer',
                'neighborhood-layer',
                'custom-polygon-layer'
            ];
            
            const sourcesToRemove = [
                // Isochrone sources
                'isochrone-circle-source',
                'intersecting-polygons-source',
                // Selected geozone highlight source (will be recreated)
                'selected-geozone-highlight',
                // Any additional analysis sources
                'hexbin-source',
                'neighborhood-source',
                'custom-polygon-source'
            ];

            // Remove specific event listeners (keep AGEBs listeners)
            if (map.current.listeners) {
                const listenersToRemove = ['mouseenter-intersecting', 'mouseleave-intersecting', 'mousemove-intersecting'];
                listenersToRemove.forEach(key => {
                    if (map.current.listeners[key]) {
                        const [event, layer] = key.split('-');
                        if (layer && map.current.getLayer(layer)) {
                            map.current.off(event, layer, map.current.listeners[key]);
                        }
                        delete map.current.listeners[key];
                    }
                });
            }

            // Remove specified layers first
            layersToRemove.forEach(layerId => {
                if (map.current.getLayer(layerId)) {
                    map.current.removeLayer(layerId);
                }
            });

            // Then remove specified sources
            sourcesToRemove.forEach(sourceId => {
                if (map.current.getSource(sourceId)) {
                    map.current.removeSource(sourceId);
                }
            });

            // Remove marker and reset coordinates
            if (circleMarkerRef.current) {
                circleMarkerRef.current.remove();
                circleMarkerRef.current = null;
                setMarkerCoordinates(null);
            }

            // Reset related states
            setIntersectingFeatures([]);
            setHoveredFeature(null);
            
            // Remove any remaining mouse events
            map.current.getCanvas().style.cursor = '';
            
        } catch (error) {
            console.error('Error removing analysis layers from map:', error);
        }
    };

    // Function to add AGEBs data to the map
    const addAgebsToMap = (agebsData, geographicUnit = 'ageb') => {
        if (!map.current || !map.current.isStyleLoaded()) {
            setTimeout(() => addAgebsToMap(agebsData, geographicUnit), 1000);
            return;
        }

        try {
            // Remove existing popup before adding new layers
            removePopup();

            // Remove existing AGEBs layers and sources if they exist
            const layersToRemove = ['agebs-layer', 'agebs-hover-detection', 'agebs-hover-layer'];
            const sourcesToRemove = ['agebs-source', 'agebs-hover-source'];

            // Remove existing event listeners
            if (map.current.listeners && map.current.listeners['mouseenter-agebs']) {
                map.current.off('mouseenter', 'agebs-hover-detection', map.current.listeners['mouseenter-agebs']);
            }
            if (map.current.listeners && map.current.listeners['mouseleave-agebs']) {
                map.current.off('mouseleave', 'agebs-hover-detection', map.current.listeners['mouseleave-agebs']);
            }
            if (map.current.listeners && map.current.listeners['mousemove-agebs']) {
                map.current.off('mousemove', 'agebs-hover-detection', map.current.listeners['mousemove-agebs']);
            }

            // Remove layers first (in reverse order to avoid dependency issues)
            layersToRemove.reverse().forEach(layerId => {
                if (map.current.getLayer(layerId)) {
                    map.current.removeLayer(layerId);
                }
            });

            // Remove sources
            sourcesToRemove.forEach(sourceId => {
                if (map.current.getSource(sourceId)) {
                    map.current.removeSource(sourceId);
                }
            });

            // Add unique IDs to features if they don't have them
            const processedData = {
                ...agebsData,
                features: agebsData.features.map((feature, index) => ({
                    ...feature,
                    id: feature.id || `ageb-${index}`
                }))
            };

            // Add AGEBs source
            map.current.addSource('agebs-source', {
                type: 'geojson',
                data: processedData
            });

            // Add hover source (empty initially)
            map.current.addSource('agebs-hover-source', {
                type: 'geojson',
                data: {
                    type: 'FeatureCollection',
                    features: []
                }
            });

            // Cache for geocoded addresses by CVEGEO
            const geocodingCache = {};

            // Function to get geocoded address from Mapbox
            const getMapboxAddress = async (feature) => {
                const cvegeo = feature.properties.cvegeo;
                if (geocodingCache[cvegeo]) {
                    return geocodingCache[cvegeo];
                }

                try {
                    // Calculate centroid of the feature
                    const centroid = turf.center(feature);
                    const [lng, lat] = centroid.geometry.coordinates;
                    
                    // Use Mapbox Geocoding API to get address - focus on neighborhood, locality, and district
                    const response = await fetch(
                        `https://api.mapbox.com/geocoding/v5/mapbox.places/${lng},${lat}.json?access_token=${mapboxgl.accessToken}&types=address,neighborhood,locality,district&language=es&limit=1`
                    );
                    
                    if (!response.ok) {
                        throw new Error('Mapbox geocoding request failed');
                    }
                    
                    const data = await response.json();

                    let address = 'Dirección no disponible';
                    
                    if (data.features && data.features.length > 0) {
                        const retrievedFeature = data.features[0];
                        const context = retrievedFeature.context || [];
                        // Extract neighborhood, locality, and district from context
                        const neighborhoodItem = context.find(c => c.id.startsWith('neighborhood'));
                        const neighborhood = neighborhoodItem ? (neighborhoodItem.text_es || neighborhoodItem.text) : null;
                        
                        const localityItem = context.find(c => c.id.startsWith('locality'));
                        const locality = localityItem ? (localityItem.text_es || localityItem.text) : null;
                        
                        const districtItem = context.find(c => c.id.startsWith('district'));
                        const district = districtItem ? (districtItem.text_es || districtItem.text) : null;
                        
                        // Build address string with available components
                        const addressParts = ["AGEB " + feature.properties.cve_ageb];
                        if (neighborhood) addressParts.push(neighborhood);
                        if (locality) addressParts.push(locality);
                        if (district) addressParts.push(district);
                        
                        if (addressParts.length > 0) {
                            address = addressParts.join(', ');
                        } else {
                            // Fallback to the main feature text if no context found
                            address = feature.text_es || feature.text || feature.place_name_es || feature.place_name;
                        }
                    }
                    
                    geocodingCache[cvegeo] = address;
                    return address;
                } catch (error) {
                    console.error('Error getting Mapbox address:', error);
                    return 'Error al obtener dirección';
                }
            };

            // Add AGEBs border layer (only borders)
            map.current.addLayer({
                id: 'agebs-layer',
                type: 'line',
                source: 'agebs-source',
                paint: {
                    'line-color': '#FFA500',
                    'line-width': 1.5,
                    'line-opacity': 0.8
                }
            });

            // Add AGEBs fill layer for hover detection (invisible but covers full area)
            map.current.addLayer({
                id: 'agebs-hover-detection',
                type: 'fill',
                source: 'agebs-source',
                paint: {
                    'fill-color': 'transparent',
                    'fill-opacity': 0
                }
            }, 'agebs-layer');

            // Add AGEBs hover layer (for highlighting hovered feature) - ABOVE the border layer
            map.current.addLayer({
                id: 'agebs-hover-layer',
                type: 'fill',
                source: 'agebs-hover-source',
                paint: {
                    'fill-color': '#000000',
                    'fill-opacity': 0.3,
                    'fill-outline-color': 'transparent'
                }
            }, 'agebs-hover-detection');

            // Initialize popup variable
            let popup = null;

            // Store event listener references
            if (!map.current.listeners) map.current.listeners = {};

            // Mouseenter event
            const mouseenterHandler = (e) => {
                const features = map.current.queryRenderedFeatures(e.point, {
                    layers: ['agebs-hover-detection']
                });
                
                if (features.length > 0) {
                    const feature = features[features.length - 1];
                    map.current.getCanvas().style.cursor = 'pointer';
                    
                    // Check if the source exists before calling setData
                    const hoverSource = map.current.getSource('agebs-hover-source');
                    if (hoverSource) {
                        hoverSource.setData({
                            type: 'FeatureCollection',
                            features: [feature]
                        });
                    }
                    
                    // Remove existing popup before creating a new one
                    removePopup();
                    
                    popupRef.current = new mapboxgl.Popup({
                        closeButton: false,
                        closeOnClick: false,
                        className: 'agebs-popup'
                    });
                    
                    const initialPopupContent = generatePopupContent(feature.properties, selectedIndicatorRef.current, null, geographicUnit);
                    
                    popupRef.current
                        .setLngLat(e.lngLat)
                        .setHTML(initialPopupContent)
                        .addTo(map.current);
                    
                    getMapboxAddress(feature).then(address => {
                        if (popupRef.current) {
                            const updatedPopupContent = generatePopupContent(feature.properties, selectedIndicatorRef.current, address, geographicUnit);
                            popupRef.current.setHTML(updatedPopupContent);
                        }
                    });
                }
            };

            // Mouseleave event
            const mouseleaveHandler = () => {
                map.current.getCanvas().style.cursor = '';
                
                // Check if the source exists before calling setData
                const hoverSource = map.current.getSource('agebs-hover-source');
                if (hoverSource) {
                    hoverSource.setData({
                        type: 'FeatureCollection',
                        features: []
                    });
                }
                
                removePopup();
            };

            // Mousemove event
            const mousemoveHandler = (e) => {
                const features = map.current.queryRenderedFeatures(e.point, {
                    layers: ['agebs-hover-detection']
                });
                
                if (features.length > 0) {
                    const feature = features[features.length - 1];
                    
                    // Check if the source exists before calling setData
                    const hoverSource = map.current.getSource('agebs-hover-source');
                    if (hoverSource) {
                        hoverSource.setData({
                            type: 'FeatureCollection',
                            features: [feature]
                        });
                    }
                    
                    if (popupRef.current) {
                        popupRef.current.setLngLat(e.lngLat);
                        
                        getMapboxAddress(feature).then(address => {
                            if (popupRef.current) {
                                const updatedPopupContent = generatePopupContent(feature.properties, selectedIndicatorRef.current, address, geographicUnit);
                                popupRef.current.setHTML(updatedPopupContent);
                            }
                        });
                    }
                }
            };

            // Store event listeners for later removal
            map.current.listeners['mouseenter-agebs'] = mouseenterHandler;
            map.current.listeners['mouseleave-agebs'] = mouseleaveHandler;
            map.current.listeners['mousemove-agebs'] = mousemoveHandler;

            // Add event listeners
            map.current.on('mouseenter', 'agebs-hover-detection', mouseenterHandler);
            map.current.on('mouseleave', 'agebs-hover-detection', mouseleaveHandler);
            map.current.on('mousemove', 'agebs-hover-detection', mousemoveHandler);
            
            // Add click event listener for AGEB selection
            const clickHandler = (e) => {
                const features = map.current.queryRenderedFeatures(e.point, {
                    layers: ['agebs-hover-detection']
                });
                                
                if (features.length > 0) {
                    const feature = features[features.length - 1];
                    
                    // Convert Mapbox vector tile feature to GeoJSON feature
                    const geojsonFeature = {
                        type: 'Feature',
                        geometry: feature.geometry,
                        properties: feature.properties,
                        id: feature.id
                    };
                    
                    // Add type property to identify as AGEB
                    const geozone = {
                        ...geojsonFeature,
                        type: 'ageb'
                    };

                    handleGeozoneSelect(geozone);
                }
            };
            
            map.current.on('click', 'agebs-hover-detection', clickHandler);
            
            // Store click handler for later removal
            map.current.listeners['click-agebs'] = clickHandler;
            
        } catch (error) {
            console.error('Error adding AGEBs to map:', error);
        }
    };

    // Function to draw intersecting polygons from indicators data
    const drawIntersectingPolygons = (circle) => {
        if (!indicatorsData || !indicatorsData.features || !map.current) {
            return;
        }

        var intersectingFeatures = [];

        try {
            // Find intersecting features
            if (scopeAnalysis === 'agebs' || scopeAnalysis === 'neighbourhood') {
                intersectingFeatures = indicatorsData.features;
                // Add the AGEBs layer for agebs and neighbourhood scope
                // Check if AGEBs layer already exists, if not add it
                if (!map.current.getLayer('agebs-layer')) {
                    addAgebsToMap(indicatorsData, scopeAnalysis === 'neighbourhood' ? 'neighbourhood' : 'ageb');
                }
            } else if (scopeAnalysis === 'isochrones') {
                // For isochrones mode, only show intersecting features
                intersectingFeatures = indicatorsData.features.filter(feature => {
                    if (feature.geometry && feature.geometry.type === 'Polygon') {
                        return turf.booleanIntersects(circle, feature);
                    }
                    return false;
                });
                
                // Create a FeatureCollection with just the intersecting features
                const intersectingCollection = {
                    type: 'FeatureCollection',
                    features: intersectingFeatures
                };
                
                // Add the AGEBs layer with just the intersecting features
                addAgebsToMap(intersectingCollection, scopeAnalysis === 'neighbourhood' ? 'neighbourhood' : 'ageb');
                
                // Update the intersecting features state
                setIntersectingFeatures(intersectingFeatures);
            }
        } catch (error) {
            console.error('Error retrieving intersecting features:', error);
        }

        drawFeatures(intersectingFeatures, selectedIndicatorRef.current);
    };

    // Function to draw intersecting polygons with a specific indicator
    const drawFeatures = (intersectingFeatures, indicatorProperty) => {
        try {
            if (intersectingFeatures.length > 0) {
                
                // Get min/max values from COLOR_BRACKETS for this indicator
                let coloredFeatures;
                
                if (indicatorProperty) {
                    // If an indicator is selected, use color gradients
                    const brackets = ColorUtils.getManualRanges(indicatorProperty);
                    
                    let minValue = null;
                    let maxValue = null;
                    let startColor = null;
                    let endColor = null;
                    
                    if (brackets && brackets.length > 0) {
                        const bracket = brackets[0]; // Get the first (and only) bracket
                        minValue = bracket.min;
                        maxValue = bracket.max;
                        startColor = bracket.color;
                        endColor = bracket.endColor;
                    }

                    // Add colors using the gradient functionality
                    coloredFeatures = intersectingFeatures.map((feature, index) => {
                        const color = ColorUtils.getManualColorForValue(
                            indicatorProperty,
                            feature.properties[indicatorProperty] || 0,
                            minValue,
                            maxValue,
                            startColor,
                            endColor,
                            'cbrt' // Use cube root for strong shift towards zero
                        );
                        
                        return {
                            ...feature,
                            properties: {
                                ...feature.properties,
                                [`${indicatorProperty}Color`]: color
                            }
                        };
                    });
                } else {
                    // If no indicator is selected, use transparent fill
                    coloredFeatures = intersectingFeatures.map(feature => ({
                        ...feature,
                        properties: {
                            ...feature.properties,
                            fillColor: 'transparent'
                        }
                    }));
                }

                // Store intersecting features for legend
                setIntersectingFeatures(intersectingFeatures);

                // Create a feature collection with intersecting polygons
                const intersectingCollection = {
                    type: 'FeatureCollection',
                    features: coloredFeatures
                };

                // Check if the layer already exists
                const layerExists = map.current.getLayer('intersecting-polygons-layer');
                const sourceExists = map.current.getSource('intersecting-polygons-source');

                if (layerExists && sourceExists) {
                    // Layer exists, just update the source data
                    map.current.getSource('intersecting-polygons-source').setData(intersectingCollection);
                    
                    // Update the paint properties if needed
                    map.current.setPaintProperty('intersecting-polygons-layer', 'fill-color', 
                        indicatorProperty ? ['get', `${indicatorProperty}Color`] : 'transparent');
                    map.current.setPaintProperty('intersecting-polygons-layer', 'fill-outline-color', 
                        indicatorProperty ? ['get', `${indicatorProperty}Color`] : 'transparent');
                } else {
                    
                    // Remove existing source and layer if they exist
                    if (map.current.getLayer('intersecting-polygons-layer')) {
                        // Remove event handlers before removing layer
                        map.current.off('mouseenter', 'intersecting-polygons-layer');
                        map.current.off('mouseleave', 'intersecting-polygons-layer');
                        map.current.off('mousemove', 'intersecting-polygons-layer');
                        map.current.removeLayer('intersecting-polygons-layer');
                    }
                    if (map.current.getSource('intersecting-polygons-source')) {
                        map.current.removeSource('intersecting-polygons-source');
                    }

                    // Add new source and layer
                    map.current.addSource('intersecting-polygons-source', {
                        type: 'geojson',
                        data: intersectingCollection
                    });

                    map.current.addLayer({
                        id: 'intersecting-polygons-layer',
                        type: 'fill',
                        source: 'intersecting-polygons-source',
                        paint: {
                            'fill-color': indicatorProperty ? ['get', `${indicatorProperty}Color`] : 'transparent',
                            'fill-opacity': 0.5,
                            'fill-outline-color': indicatorProperty ? ['get', `${indicatorProperty}Color`] : 'transparent'
                        }
                    });

                    // Add event handlers only when creating new layer
                    map.current.on('mouseenter', 'intersecting-polygons-layer', (e) => {
                        if (e.features.length > 0) {                        
                            setHoveredFeature(e.features[0]);
                        }
                    });

                    map.current.on('mouseleave', 'intersecting-polygons-layer', () => {
                        map.current.getCanvas().style.cursor = '';
                        setHoveredFeature(null);
                    });

                    map.current.on('mousemove', 'intersecting-polygons-layer', (e) => {
                        if (e.features.length > 0) {
                            setHoveredFeature(e.features[0]);
                        }
                    });
                }
            }
        } catch (error) {
            console.error('Error drawing intersecting polygons:', error);
        }
    };

    // Map event handlers are now managed by TransportSystemsPanel

    // Transport layer management is now handled by TransportSystemsPanel

    // Hide floating actions when other panels are shown
    React.useEffect(() => {
        if (indicatorsVisible || transportSystemsVisible || selectedLine || selectedStation || selectedGeozone) {
            setShowFloatingActions(false);
            if (tappedMarkerRef.current) {
                tappedMarkerRef.current.remove();
                tappedMarkerRef.current = null;
            }
            setGeocodedAddress('');
        }
    }, [indicatorsVisible, transportSystemsVisible, selectedLine, selectedStation, selectedGeozone]);

    // Remove station marker when transport systems panel is closed
    React.useEffect(() => {
        if (!transportSystemsVisible && window.removeStationMarker) {
            window.removeStationMarker();
        }
    }, [transportSystemsVisible]);

    // Function to highlight the selected geozone with blue color
    const highlightSelectedGeozone = (geozone, retryCount = 0) => {
        // Check if geozone is valid
        if (!geozone || !geozone.geometry || !geozone.properties) {
            return;
        }
        
        // Prevent infinite loops
        if (retryCount > 10) {
            return;
        }
        
        if (!map.current || !map.current.isStyleLoaded()) {
            setTimeout(() => highlightSelectedGeozone(geozone, retryCount + 1), 500);
            return;
        }

        // Wait for AGEBs layer to be ready
        const agebsLayer = map.current.getLayer('agebs-layer');
        if (!agebsLayer) {
            setTimeout(() => highlightSelectedGeozone(geozone, retryCount + 1), 300);
            return;
        }

        try {
            
            // Remove existing selected geozone highlight if it exists
            const existingHighlightLayer = map.current.getLayer('selected-geozone-highlight');
            const existingHighlightSource = map.current.getSource('selected-geozone-highlight');

            if (existingHighlightLayer) {
                map.current.removeLayer('selected-geozone-highlight');
            }
            if (existingHighlightSource) {
                map.current.removeSource('selected-geozone-highlight');
            }

            // Create a feature collection with just the selected geozone
            const selectedFeature = {
                type: 'FeatureCollection',
                features: [geozone]
            };

            // Add source for the selected geozone highlight
            map.current.addSource('selected-geozone-highlight', {
                type: 'geojson',
                data: selectedFeature
            });

            // Add layer to highlight the selected geozone with blue color
            map.current.addLayer({
                id: 'selected-geozone-highlight',
                type: 'fill',
                source: 'selected-geozone-highlight',
                paint: {
                    'fill-color': '#0066CC',
                    'fill-opacity': 0.6,
                    'fill-outline-color': '#0066CC'
                }
            }, 'agebs-layer'); // Insert above the AGEBs border layer
            
            // Verify the layer was added
            const newHighlightLayer = map.current.getLayer('selected-geozone-highlight');
            
        } catch (error) {
            console.error('Error highlighting selected geozone:', error);
            console.error('Error details:', error.message);
            console.error('Error stack:', error.stack);
        }
    };

    // Function to safely remove popup
    const removePopup = () => {
        if (popupRef.current) {
            popupRef.current.remove();
            popupRef.current = null;
        }
    };

    // Add cleanup effect
    React.useEffect(() => {
        return () => {
            removePopup();
        };
    }, []);

    // Update popup cleanup in removeAllAnalysisLayers
    React.useEffect(() => {
        return () => {
            removePopup();
        };
    }, []);

    // Add cleanup when indicators visibility changes
    React.useEffect(() => {
        if (!indicatorsVisible) {
            // Only remove the data visualization layers, keep boundaries and hover effects
            removeAgebDataLayers();
            setSelectedIndicator(null);
        } else if (indicatorsVisible && selectedIndicator && indicatorsData && indicatorsData.features) {
            // Ensure AGEBs layer is present when indicators are visible and we have a selected indicator
            if (!map.current.getLayer('agebs-layer')) {
                addAgebsToMap(indicatorsData, 'ageb');
            }
        }
    }, [indicatorsVisible]);

    // Add cleanup when scope analysis changes
    React.useEffect(() => {
        // Only remove all layers when switching away from agebs/neighbourhood to other analysis types
        if (scopeAnalysis && scopeAnalysis !== 'agebs' && scopeAnalysis !== 'neighbourhood') {
            removeAllAnalysisLayers();
        } else if (scopeAnalysis === null) {
            // Remove all layers when scope analysis is null
            removeAllAnalysisLayers();
            // Hide indicators panel when scope analysis is null
            setIndicatorsVisible(false);
        }
        
        // Only proceed with drawing if we have a valid analysis type
        if (scopeAnalysis) {
            const position = markerCoordinates || [map.current.getCenter().lng, map.current.getCenter().lat];
            const circle = turf.circle(position, currentRadiusRef.current, {
                steps: 64,
                units: 'meters'
            });
            drawIntersectingPolygons(circle);
        }
    }, [scopeAnalysis]);

    // Add cleanup when isochrones visibility changes
    React.useEffect(() => {
        if (!isochronasVisible) {
            removeAllAnalysisLayers();
            setScopeAnalysis(null);
        }
    }, [isochronasVisible]);

    // Add cleanup on component unmount
    React.useEffect(() => {
        return () => {
            removeAllAnalysisLayers();
        };
    }, []);

    // Update intersecting features when marker coordinates change
    React.useEffect(() => {
        if (scopeAnalysis === 'isochrones' && markerCoordinates && map.current) {
            const circle = turf.circle(markerCoordinates, currentRadiusRef.current, {
                steps: 64,
                units: 'meters'
            });
            drawIntersectingPolygons(circle);
        }
    }, [markerCoordinates, scopeAnalysis]);

    // Handler for crime year changes
    const handleCrimeYearChange = (year) => {
        setSelectedYearCrime(year);
        
        // If a crime indicator is currently selected, switch to the same category for the new year
        if (selectedIndicator && (
            selectedIndicator.startsWith('thefts_') || 
            selectedIndicator.startsWith('cell_phone_thefts_') ||
            selectedIndicator.startsWith('harrasment_') ||
            selectedIndicator.startsWith('sexual_assault_') ||
            selectedIndicator.startsWith('taxi_thefts_') ||
            selectedIndicator.startsWith('house_thefts_')
        )) {
            // Extract the crime type from the current indicator
            let crimeType = '';
            if (selectedIndicator.startsWith('thefts_')) {
                crimeType = 'thefts';
            } else if (selectedIndicator.startsWith('cell_phone_thefts_')) {
                crimeType = 'cell_phone_thefts';
            } else if (selectedIndicator.startsWith('harrasment_')) {
                crimeType = 'harrasment';
            } else if (selectedIndicator.startsWith('sexual_assault_')) {
                crimeType = 'sexual_assault';
            } else if (selectedIndicator.startsWith('taxi_thefts_')) {
                crimeType = 'taxi_thefts';
            } else if (selectedIndicator.startsWith('house_thefts_')) {
                crimeType = 'house_thefts';
            }
            
            // Set the new indicator for the selected year
            if (crimeType) {
                const newIndicator = `${crimeType}_${year}`;
                setSelectedIndicator(newIndicator);
            }
        }
    };

    // Redraw features when crime year changes
    React.useEffect(() => {
        if (indicatorsVisible && selectedIndicator && map.current && !isClearingDueToSectionClose) {
            // Use marker coordinates if they exist, otherwise use map center
            const position = markerCoordinates || [map.current.getCenter().lng, map.current.getCenter().lat];
            const circle = turf.circle(position, currentRadiusRef.current, {
                steps: 64,
                units: 'meters'
            });

            drawIntersectingPolygons(circle);
        }
    }, [selectedYearCrime]);

    return (
        <div className="map-admin-container">
            <TopNavigationBar onHelpClick={onHelpClick} />

            <div ref={mapContainer} className="map-container" />

            {!isMobile && !hideLoadingModal && (
                <LoadingModal 
                    isVisible={indicatorsLoading} 
                    message="Cargando datos de indicadores..." 
                    progress={downloadProgress}
                />
            )}

            {!showFloatingActions && !hideVerticalPanel && (
                <VerticalPanelContainer 
                    map={map}
                    showSearchDialog={showSearchDialog}
                    setShowSearchDialog={setShowSearchDialog}
                    onLineSelect={handleLineSelect}
                    indicatorsData={indicatorsData}
                    indicatorsLoading={indicatorsLoading}
                    indicatorsError={indicatorsError}
                    indicatorsVisible={indicatorsVisible}
                    setIndicatorsVisible={setIndicatorsVisible}
                    onElementAnalysisClick={handleElementAnalysisClick}
                    intersectingFeatures={intersectingFeatures}
                    hoveredFeature={hoveredFeature}
                    selectedIndicator={selectedIndicator}
                    onIndicatorSelect={(indicator) => {
                        setSelectedIndicator(indicator ? indicator.property : null);
                        // Set scope analysis to agebs when selecting indicators
                        setScopeAnalysis('agebs');
                        // Use marker coordinates if they exist, otherwise use map center
                        if (indicatorsVisible && map.current && !isClearingDueToSectionClose) {
                            // Ensure AGEBs layer is present when selecting indicators
                            if (indicatorsData && indicatorsData.features && !map.current.getLayer('agebs-layer')) {
                                addAgebsToMap(indicatorsData, 'ageb');
                            }
                            
                            const position = markerCoordinates || [map.current.getCenter().lng, map.current.getCenter().lat];
                            const circle = turf.circle(position, currentRadiusRef.current, {
                                steps: 64,
                                units: 'meters'
                            });

                            drawIntersectingPolygons(circle);
                        }
                    }}
                    selectedRadius={selectedRadius}
                    onRadiusChange={handleRadiusChange}
                    transportSystemsVisible={transportSystemsVisible}
                    setTransportSystemsVisible={setTransportSystemsVisible}
                    isochronasVisible={isochronasVisible}
                    setIsochronasVisible={setIsochronasVisible}
                    selectedYearCrime={selectedYearCrime}
                    onCrimeYearChange={handleCrimeYearChange}
                    selectedStation={selectedStation}
                    onCloseStationDetails={handleCloseStationDetails}
                    selectedLine={selectedLine}
                    onCloseLineDetails={handleCloseLineInfo}
                    lineDetailsPanelRef={lineDetailsPanelRef}
                    selectedGeozone={selectedGeozone}
                    onCloseGeozoneDetails={handleGeozoneClose}
                    geozoneDetailsPanelRef={geozoneDetailsPanelRef}
                    scopeAnalysis={scopeAnalysis}
                    removeAllAnalysisLayers={removeAllAnalysisLayers}
                    removeAgebDataLayers={removeAgebDataLayers}
                    setSelectedIndicator={setSelectedIndicator}
                    setIsClearingDueToSectionClose={setIsClearingDueToSectionClose}
                    onStationSelect={(station) => setSelectedStation(station)}
                    onShowFloatingActions={(show) => setShowFloatingActions(show)}
                    onLayerPanelCollapse={(collapsed) => setIsLayerPanelCollapsed(collapsed)}
                />
            )}
        </div>
    );
}

// Make the component available globally
window.MapAdminApp = MapAdminApp;

// Make the helper function available globally
window.getIndicatorDisplayName = getIndicatorDisplayName; 