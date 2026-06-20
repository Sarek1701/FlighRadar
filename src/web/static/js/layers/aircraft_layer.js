const AIRCRAFT_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <path fill="{{COLOR}}" stroke="#111318" stroke-width="0.5"
    d="M12 2 L15 9 L22 10 L17 14 L15 22 L12 18 L9 22 L7 14 L2 10 L9 9 Z"/>
</svg>`;

function aircraftStyle(feature) {
  const cog    = feature.get('course_over_ground') ?? 0;
  const alt    = feature.get('altitude') ?? 0;
  const color  = altitudeColor(alt);
  const svg    = AIRCRAFT_SVG.replace('{{COLOR}}', color);
  const src    = 'data:image/svg+xml;utf8,' + encodeURIComponent(svg);

  return new ol.style.Style({
    image: new ol.style.Icon({
      src,
      rotation: (cog * Math.PI) / 180,
      rotateWithView: true,
      scale: 1,
    }),
    text: new ol.style.Text({
      text: feature.get('callsign') ?? feature.get('icao'),
      offsetY: 18,
      font: '11px Arial, sans-serif',
      fill:   new ol.style.Fill({ color: '#f0f4f8' }),
      stroke: new ol.style.Stroke({ color: '#111318', width: 3 }),
    }),
  });
}

function altitudeColor(alt) {
  if (alt > 30000) return '#7dd3fc'; // haute altitude — bleu clair
  if (alt > 15000) return '#86efac'; // moyenne     — vert
  if (alt > 5000)  return '#fde047'; // basse        — jaune
  return '#f87171';                  // très basse   — rouge
}

export function createAircraftLayer() {
  const source = new ol.source.Vector();
  return new ol.layer.Vector({
    source,
    style: aircraftStyle,
    renderMode: 'image',
  });
}

export function updateAircraftLayer(layer, snapshot) {
  const source = layer.getSource();

  snapshot.forEach(data => {
    if (data.lat == null || data.lon == null) return;

    let feature = source.getFeatureById(data.icao);
    if (!feature) {
      feature = new ol.Feature({
        geometry: new ol.geom.Point(ol.proj.fromLonLat([data.lon, data.lat])),
      });
      feature.setId(data.icao);
      source.addFeature(feature);
    } else {
      feature.getGeometry().setCoordinates(
        ol.proj.fromLonLat([data.lon, data.lat])
      );
    }

    // Met à jour tous les attributs
    feature.setProperties({
      icao:               data.icao,
      callsign:           data.callsign,
      altitude:           data.altitude,
      ground_speed:       data.ground_speed,
      course_over_ground: data.course_over_ground,
      vertical_speed:     data.vertical_speed,
      selected_altitude:  data.selected_altitude,
      squawk:             data.squawk,
    });
  });

  // Supprime les avions absents du snapshot
  const activeIcaos = new Set(snapshot.map(d => d.icao));
  source.getFeatures().forEach(f => {
    if (!activeIcaos.has(f.getId())) source.removeFeature(f);
  });
}