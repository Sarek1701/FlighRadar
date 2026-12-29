// =====================================================
// STYLE CACHE
// =====================================================

const styleCache = new Map();

function getCachedStyle(key, builder) {
    if (!styleCache.has(key)) {
        styleCache.set(key, builder());
    }
    return styleCache.get(key);
}

export const runwayStyle = getCachedStyle("runway", () =>
new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: "#C0C7D1",
        width: 8
    })
})
);

export const taxiwayStyle = getCachedStyle("taxiway", () =>
new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: "#707880",
        width: 2
    })
})
);

export const apronStyle = getCachedStyle("apron", () =>
new ol.style.Style({
    fill: new ol.style.Fill({
        color: "rgba(155,164,176,0.15)"
    }),
    stroke: new ol.style.Stroke({
        color: "#8A939E",
        width: 1
    })
})
);

export const defaultAirportStyle = getCachedStyle("default_airport", () =>
new ol.style.Style({
    stroke: new ol.style.Stroke({
        color: "#9ba4b0",
        width: 2
    })
})
);

export const helipadStyle = getCachedStyle("helipad", () =>
new ol.style.Style({
    text: new ol.style.Text({
        text: "H",
        font: "bold 14px sans-serif",
        fill: new ol.style.Fill({
            color: "#C0C7D1"
        }),
        stroke: new ol.style.Stroke({
            color: "#25292f",
            width: 2
        })
    })
})
);


export function createAerodromeLabel(feature, resolution) {

    const icao = feature.get("icao");
    const name = feature.get("name");

    const zoom = window.map.getView().getZoomForResolution(resolution);

    let label = "";

    if (zoom >= 11) {
        label = icao ? `${icao} ${name || ""}` : (name || "");
    } else {
        label = icao ? icao : (name || "");
    }

    const key = `aero_label_${label}`;

    return getCachedStyle(key, () =>
    new ol.style.Style({
        text: new ol.style.Text({
            text: label,
            font: "12px sans-serif",
            fill: new ol.style.Fill({
                color: "#d0d6de"
            }),
            stroke: new ol.style.Stroke({
                color: "#25292f",
                width: 3
            }),
            offsetY: -10
        })
    })
    );
}

export function createParkingStyle(feature) {

    const ref = feature.get("ref") || "";
    const key = `parking_${ref}`;

    return getCachedStyle(key, () =>
    new ol.style.Style({
        image: new ol.style.Circle({
            radius: 3,
            fill: new ol.style.Fill({
                color: "#8FA3B8"
            })
        }),
        text: new ol.style.Text({
            text: ref,
            offsetY: -10,
            font: "10px sans-serif",
            fill: new ol.style.Fill({
                color: "#BFC8D2"
            })
        })
    })
    );
}

export function createNavAidStyle(feature) {

    return getCachedStyle("navaid", () =>
    new ol.style.Style({
        image: new ol.style.RegularShape({
            points: 4,
            radius: 6,
            angle: Math.PI / 4,
            stroke: new ol.style.Stroke({
                color: "#FFD060",
                width: 2
            }),
            fill: new ol.style.Fill({
                color: "rgba(255,208,96,0.15)"
            })
        })
    })
    );
}

export function createHeliportStyle(feature) {

    const name = feature.get("name") || "H";
    const key = `heliport_${name}`;

    return getCachedStyle(key, () =>
    new ol.style.Style({
        text: new ol.style.Text({
            text: name,
            font: "11px sans-serif",
            fill: new ol.style.Fill({
                color: "#C0C7D1"
            })
        })
    })
    );
}
