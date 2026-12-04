// Use the local backend while developing, the deployed one otherwise.
// Replace the URL below with your backend's Vercel URL.
const isLocal = ['localhost', '127.0.0.1', ''].includes(window.location.hostname);
const API_BASE = isLocal ? 'http://127.0.0.1:8000' : 'https://fuel-price-tracker-api.vercel.app';

// Specify the API endpoint for user data
const vicApiUrl = `${API_BASE}/stations_victoria`;
const nswApiUrl = `${API_BASE}/stations_new_south_wales`;
const location_api_url = `${API_BASE}/location`;
const myForm = document.getElementById('location-form');

// Intial map API setup
const melbourneCoordinates = [-35.2820, 149.1290]
const key = 'gIWAca93hZdDMgKZiw8U';
const map = L.map('myMap').setView(melbourneCoordinates, 6); //starting position


L.tileLayer(`https://api.maptiler.com/maps/streets-v4/{z}/{x}/{y}.png?key=${key}`,{ //style URL
    tileSize: 512,
    zoomOffset: -1,
    minZoom: 1,
    attribution: "\u003ca href=\"https://www.maptiler.com/copyright/\" target=\"_blank\"\u003e\u0026copy; MapTiler\u003c/a\u003e \u003ca href=\"https://www.openstreetmap.org/copyright\" target=\"_blank\"\u003e\u0026copy; OpenStreetMap contributors\u003c/a\u003e",
    crossOrigin: true
}).addTo(map);

const fuelIcon = L.divIcon({
    html: '⛽',
    className: 'fuel-marker',
    iconSize: [30, 30],
    iconAnchor: [15, 10]
});

const centreIcon = L.divIcon({
    html: '🟣',
    className: 'search-centre',
    iconSize: [30, 30],
    iconAnchor: [12, 10]
})

const pinIcon = L.icon({
    iconUrl: 'assets/map_pin_star.svg',
    iconSize: [50, 50],
	iconAnchor: [23, 50]
})

const stationIcon = L.icon({
    iconUrl: 'assets/fuel_pump.svg',
    iconSize: [30, 30],
	iconAnchor: [0, 0]
})

const markerGroup = L.layerGroup().addTo(map);

// search_button = document.getElementById('search-btn');
myForm.addEventListener("submit", displayStations);

async function displayStations(event) {
    event.preventDefault(); // Prevent page reload
    markerGroup.clearLayers();

    const formData = new FormData(myForm);
    const params = new URLSearchParams(formData);

    console.log(formData);
    console.log(params);

    try {
    const location_response = await fetch(`${location_api_url}?${params}`);
    const location_result = await location_response.json();
    let apiUrl;

    if (location_result) {
        if (location_result["state"] === 'Victoria') {
            console.log('Location in Victoria');
            apiUrl = vicApiUrl;
        } else if (location_result["state"] === 'New South Wales' || location_result["state"] === 'Tasmania') {
            console.log('Location in NSW');
            apiUrl = nswApiUrl;
        } else {
            console.log('Location not available');
        }
    } else {
        console.log("Location doesn't exist");
        return;
    }
    console.log(location_result);

    centreCoordinates = [location_result["latitude"], location_result["longitude"]]
    L.marker(centreCoordinates, {icon: pinIcon})
    .addTo(markerGroup)
    // .bindPopup(params.get('location'));

    const response = await fetch(`${apiUrl}?${params}`);
    const result = await response.json();
    console.log('Success:', result);

    if (result.length === 0) {
        alert("No fuel stations within specified distance");
    }

    for (let step = 0; step < result.length; step++) {
        console.log(`Name: ${result[step]["name"]}`);
        console.log(`Address: ${result[step]["address"]}`);
        console.log(`Price: ${result[step]["price"]}c`);
        console.log(`Fuel: ${result[step]["fuel_type"]}`);
        console.log(`Distance: ${result[step]["distance"]}km`);
        
        L.marker([result[step]["latitude"], result[step]["longitude"]], {icon: stationIcon})
        .addTo(markerGroup)
        .bindPopup(`${result[step]["fuel_type"]} ${result[step]["name"]}: ${result[step]["price"]}c/L, ${result[step]["distance"]}km`);
    }
    map.setView([location_result["latitude"], location_result["longitude"]], 15)
    } catch (error) {
        console.error('Error:', error);
    }

}
