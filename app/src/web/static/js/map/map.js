import { createAirportLayer } from "../layers/airport_layer.js";
import { createGridLayer } from "../layers/grid_layer.js";
import { createAircraftLayer, updateAircraftLayer } from "../layers/aircraft_layer.js";

const radarCenter = ol.proj.fromLonLat([-4.486, 48.390]);

// 1. Toutes les couches déclarées avant la carte
const osmLayer = new ol.layer.Tile({
    source: new ol.source.OSM(),
    visible: false
});

const landLayer = new ol.layer.Vector({
    source: new ol.source.Vector({
        url: "/static/data/land.geojson",
        format: new ol.format.GeoJSON()
    }),
    renderMode: "image"
});

const airportLayer = createAirportLayer();
const gridLayer = createGridLayer(radarCenter);
const aircraftLayer = createAircraftLayer();  // déclaré avant map

// 2. La carte
const map = new ol.Map({
    target: "map",
    layers: [osmLayer, landLayer, airportLayer, gridLayer, aircraftLayer],
    view: new ol.View({
        center: radarCenter,
        zoom: 8
    })
});

// 3. SSE après que tout est prêt
const es = new EventSource('/events');
es.onmessage = (e) => {
    try {
        const snapshot = JSON.parse(e.data);
        console.debug('[SSE] plane snapshot', snapshot);
        updateAircraftLayer(aircraftLayer, snapshot);

        if (snapshot.length > 0 && !window._aircraftLayerInitialized) {
            const firstPlane = snapshot[0];
            if (firstPlane.lon != null && firstPlane.lat != null) {
                map.getView().setCenter(ol.proj.fromLonLat([firstPlane.lon, firstPlane.lat]));
                window._aircraftLayerInitialized = true;
            }
        }
    } catch (error) {
        console.error('[SSE] failed to parse event data', error, e.data);
    }
};

landLayer.setStyle(

    new ol.style.Style({

        fill:
        new ol.style.Fill({

            color:
            "#343a42"
        }),

        stroke:
        new ol.style.Stroke({

            color:
            "#4a5562",

            width: 1
        })
    })
);

map.getView().on("change:resolution", () => {
    airportLayer.changed(); // ⚡ force refresh labels proprement
});

const view = map.getView();

view.setMinZoom(6);
view.setMaxZoom(16);

osmLayer.setZIndex(0);
landLayer.setZIndex(1);
gridLayer.setZIndex(2);
airportLayer.setZIndex(3);
aircraftLayer.setZIndex(10);

window.map = map;
window.osmLayer = osmLayer;
window.airportLayer = airportLayer;
window.gridLayer = gridLayer;
window.aircraftLayer = aircraftLayer;
window.landLayer = landLayer;

function setBaseMap(source) {
    osmLayer.setVisible(source === "osm");
    landLayer.setVisible(source !== "osm");
    gridLayer.setVisible(source !== "osm");
}

const baseMapControls = document.querySelectorAll('input[name="base-map"]');
baseMapControls.forEach((control) => {
    control.addEventListener("change", (event) => {
        if (event.target.checked) {
            setBaseMap(event.target.value);
        }
    });
});

window.dispatchEvent(new Event("map-ready"));
