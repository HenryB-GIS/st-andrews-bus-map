/* Portfolio revision, December 2026, AI-assisted; source history in README. */
(() => {
  'use strict';
  const status = document.getElementById('map-status');
  const count = document.getElementById('count');
  const list = document.getElementById('stop-list');
  const search = document.getElementById('search');
  const reset = document.getElementById('reset');
  const panel = document.querySelector('.map-panel');
  const back = document.getElementById('back');
  let lastResult;
  if (!Array.isArray(window.STOPS?.features) || !window.STOPS.features.length) {
    search.disabled = true;
    document.getElementById('map').hidden = true;
    status.textContent = 'The archived data could not load. Use the GeoJSON download or visit the repository.';
    count.textContent = 'Stop data unavailable.';
    document.querySelector('.map-toolbar').hidden = true;
    return;
  }
  const stops = [...window.STOPS.features].sort((a,b) => a.properties.CommonName.localeCompare(b.properties.CommonName) || a.properties.NaptanCode.localeCompare(b.properties.NaptanCode));
  const markers = new Map();
  let map;
  let bounds;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function popupFor(stop) {
    const box = document.createElement('div');
    const title = document.createElement('strong');
    title.textContent = stop.properties.CommonName;
    box.append(title);
    for (const text of [stop.properties.Street, 'Stop ' + stop.properties.NaptanCode, 'Historical location · 2024 snapshot']) {
      const line = document.createElement('div');
      line.textContent = text;
      box.append(line);
    }
    return box;
  }
  function selectStop(stop) {
    if (!map) return;
    const [lon,lat] = stop.geometry.coordinates;
    // Centre first so Leaflet measures the popup at its final zoom.
    map.setView([lat,lon],17,{animate:false});
    markers.get(stop.properties.NaptanCode).openPopup();
    if (window.matchMedia('(max-width: 720px)').matches) {
      back.hidden = false;
      back.focus({preventScroll:true});
      panel.scrollIntoView({block:'start'});
    }
  }
  function renderList() {
    const query = search.value.trim().toLocaleLowerCase();
    const visible = stops.filter(s => [s.properties.CommonName,s.properties.Street,s.properties.NaptanCode].join(' ').toLocaleLowerCase().includes(query));
    list.replaceChildren();
    lastResult = null;
    back.hidden = true;
    count.textContent = `${visible.length} of ${stops.length} archived stops.${map ? " All stops remain on the map." : ""}`;
    for (const stop of visible) {
      const item = document.createElement('li');
      const button = document.createElement(map ? 'button' : 'div');
      if (map) button.type = 'button';
      button.textContent = stop.properties.CommonName;
      const detail = document.createElement('small');
      detail.textContent = `${stop.properties.Street} · ${stop.properties.NaptanCode}`;
      button.append(detail);
      if (map) button.addEventListener('click', () => {
        lastResult = button;
        selectStop(stop);
      });
      item.append(button); list.append(item);
    }
    if (!visible.length) {
      const item = document.createElement('li');item.textContent = 'No matching stop. Try a street name or clear the search.';list.append(item);
    }
  }
  back.addEventListener('click', () => {
    (lastResult || search).focus();
  });
  if (window.L) {
    map = L.map('map',{scrollWheelZoom:false,minZoom:11,maxZoom:18,
      fadeAnimation:!reducedMotion,zoomAnimation:!reducedMotion,markerZoomAnimation:!reducedMotion});
    const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
      maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
    });
    let tileFailed = false;
    tiles.on('tileerror',() => {tileFailed = true;status.textContent = 'Some basemap tiles could not load. Stop markers, search and the download remain available.';});
    tiles.on('load',() => {if (!tileFailed) status.textContent = 'Select a stop or use the search list. Use + / − to zoom.';});
    tiles.addTo(map);
    const layer = L.geoJSON(window.STOPS,{
      pointToLayer:(feature,latlng) => L.marker(latlng,{
        icon:L.divIcon({className:'stop-dot',iconSize:[12,12],iconAnchor:[6,6]}),
        title:feature.properties.CommonName + ' · ' + feature.properties.NaptanCode,
        // The same 121 stops are keyboard buttons in the searchable list.
        alt:feature.properties.CommonName,keyboard:false
      }),
      onEachFeature:(feature,marker) => {
        marker.bindPopup(popupFor(feature));
        markers.set(feature.properties.NaptanCode,marker);
      }
    }).addTo(map);
    bounds = layer.getBounds().pad(.08);map.fitBounds(bounds);
    L.control.scale({imperial:false}).addTo(map);
    reset.addEventListener('click',() => {search.value='';renderList();map.closePopup();map.fitBounds(bounds,{animate:!reducedMotion});});
  } else {
    status.textContent = 'The map library could not load. The searchable stop list and GeoJSON download still work.';
    document.getElementById('map').hidden = true;
    document.querySelector('.map-toolbar').hidden = true;
  }
  search.addEventListener('input',renderList);
  renderList();
})();
