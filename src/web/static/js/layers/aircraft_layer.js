export function createAircraftLayer() {

    const source = new ol.source.Vector();

    return new ol.layer.Vector({
        source: source,
        renderMode: "image"
    });
}
