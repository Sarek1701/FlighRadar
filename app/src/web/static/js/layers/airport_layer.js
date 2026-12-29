import {
    taxiwayStyle,
    apronStyle,
    defaultAirportStyle,
    helipadStyle,
    createAerodromeLabel,
    createParkingStyle,
    createNavAidStyle,
    createHeliportStyle
} from "../styles/airport_styles.js";


export function createAirportLayer() {
    const layer = new ol.layer.Vector({
        source: new ol.source.Vector({
            url: "/static/data/airports.geojson",
            format: new ol.format.GeoJSON()
        }),
        renderMode: "image",
        declutter: true
    });

    layer.setStyle((feature, resolution) => {

        airportLayer.setStyle(

            function (feature, resolution) {
                const zoom =
                map.getView().getZoomForResolution(resolution);

                const aeroway =
                feature.get("aeroway");

                if (zoom < 9) {
                    return null;
                }

                if (
                    (aeroway === "parking_position" || aeroway === "helipad")
                    && zoom < 13
                ) {
                    return null;
                }

                if (aeroway === "runway") {
                    return new ol.style.Style({

                        stroke:
                        new ol.style.Stroke({

                            color: "#C0C7D1",

                            width:
                            Math.max(
                                2,
                                zoom - 8
                            )
                        })
                    });
                }

                if (aeroway === "taxiway") {
                    return taxiwayStyle;
                }

                if (aeroway === "apron") {
                    return apronStyle;
                }

                if (aeroway === "aerodrome") {
                    return createAerodromeLabel(
                        feature,
                        resolution
                    );
                }

                if (aeroway === "helipad") {
                    return helipadStyle;
                }

                if (aeroway === "heliport") {
                    return createHeliportStyle(
                        feature
                    );
                }
                if (aeroway === "parking_position") {
                    return createParkingStyle(
                        feature
                    );
                }
                if (aeroway === "navigationaid") {
                    return createNavAidStyle(
                        feature
                    );
                }

                return defaultAirportStyle;
            }
        );
    });

    return layer;
}
