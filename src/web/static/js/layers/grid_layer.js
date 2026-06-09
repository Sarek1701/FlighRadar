
// =====================================================
// Grid Layer (radar circles + radials)
// =====================================================

export function createGridLayer(radarCenter) {


    function addDistanceLabel(gridSource, center, radiusMeters, text) {

        const east = [
            center[0] + radiusMeters, // axe X (est)
            center[1]
        ];

        const west = [
            center[0] - radiusMeters, // axe X (est)
            center[1]
        ];

        const featureEast = new ol.Feature({
            geometry: new ol.geom.Point(east)
        });

        featureEast.setStyle(
            new ol.style.Style({
                text: new ol.style.Text({
                    text: text,
                    font: "11px monospace",
                    fill: new ol.style.Fill({
                        color: "#AAB4C0"
                    }),
                    stroke: new ol.style.Stroke({
                        color: "#1C1F24",
                        width: 3
                    }),
                    offsetX: 12,
                    offsetY: -2

                })
            })
        );

        const featureWest = new ol.Feature({
            geometry: new ol.geom.Point(west)
        });

        featureWest.setStyle(
            new ol.style.Style({
                text: new ol.style.Text({
                    text: text,
                    font: "11px monospace",
                    fill: new ol.style.Fill({
                        color: "#AAB4C0"
                    }),
                    stroke: new ol.style.Stroke({
                        color: "#1C1F24",
                        width: 3
                    }),
                    offsetX: -12,
                    offsetY: -2

                })
            })
        );

        gridSource.addFeature(featureEast);
        gridSource.addFeature(featureWest);
    }

    const gridSource = new ol.source.Vector();

    // =====================================================
    // Anneaux de distance (NM -> mètres)
    // =====================================================

    function createRadarCircle(center, radiusMeters, points = 256) {

        const coords = [];

        for (let i = 0; i <= points; i++) {

            const angle = (i / points) * 2 * Math.PI;

            const x = center[0] + Math.cos(angle) * radiusMeters;
            const y = center[1] + Math.sin(angle) * radiusMeters;

            coords.push([x, y]);
        }

        return new ol.geom.Polygon([coords]);
    }

    const ringsNm = [10, 20, 40, 80, 120, 150];

    ringsNm.forEach(radiusNm => {

        gridSource.addFeature(
            new ol.Feature({
                geometry: createRadarCircle(radarCenter, radiusNm * 1852)
            })
        );

        addDistanceLabel(
            gridSource,
            radarCenter,
            radiusNm * 1852,
            `${radiusNm} NM`
        );
    });

    // =====================================================
    // Radiales (tous les 30°)
    // =====================================================

    for (let angle = 0; angle < 360; angle += 30) {

        const rad = angle * Math.PI / 180;
        const length = 150 * 1852;

        const x = radarCenter[0] + Math.sin(rad) * length;
        const y = radarCenter[1] + Math.cos(rad) * length;

        const line = new ol.geom.LineString([
            radarCenter,
            [x, y]
        ]);

        gridSource.addFeature(
            new ol.Feature({
                geometry: line
            })
        );
    }

    // =====================================================
    // Layer
    // =====================================================

    const layer = new ol.layer.Vector({
        source: gridSource,
        renderMode: "image"
    });

    // =====================================================
    // Style (comme ton code actuel)
    // =====================================================

    layer.setStyle(
        new ol.style.Style({
            stroke: new ol.style.Stroke({
                color: "rgba(120,130,145,0.35)",
                                        width: 1
            })
        })
    );

    return layer;
}
