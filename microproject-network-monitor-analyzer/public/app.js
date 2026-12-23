async function postJson(url, payload) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

function render(targetId, data) {
  document.getElementById(targetId).textContent = JSON.stringify(data, null, 2);
}

async function checkHealth() {
  try {
    const res = await fetch('/api/health');
    const data = await res.json();
    document.getElementById('health-pill').textContent = data.status === 'ok' ? 'Engine Online' : 'Offline';
  } catch (err) {
    document.getElementById('health-pill').textContent = 'Offline';
  }
}

document.getElementById('subnet-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/subnet', {
    cidr: document.getElementById('cidr-input').value,
    subnets: Number(document.getElementById('subnet-count').value)
  });
  render('subnet-output', data);
});

document.getElementById('routing-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/routing', {
    source: document.getElementById('router-select').value
  });
  render('routing-output', data);
});

document.getElementById('icmp-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/icmp', {
    type: Number(document.getElementById('icmp-type').value),
    payload: document.getElementById('icmp-payload').value
  });
  render('icmp-output', data);
});

document.getElementById('transport-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/transport', {
    packet_count: Number(document.getElementById('pkt-count').value),
    payload_size: Number(document.getElementById('pkt-size').value)
  });
  render('transport-output', data);
});

document.getElementById('dns-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/dns', {
    domain: document.getElementById('dns-domain').value,
    record_type: document.getElementById('dns-type').value
  });
  render('dns-output', data);
});

document.getElementById('sdn-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const data = await postJson('/api/sdn', {
    src_ip: '10.0.0.1',
    dst_ip: document.getElementById('sdn-dst-ip').value,
    dst_port: Number(document.getElementById('sdn-dst-port').value)
  });
  render('sdn-output', data);
});

document.getElementById('rtp-btn').addEventListener('click', async () => {
  const data = await postJson('/api/rtp', { total_packets: 20, drop_sequences: [6, 14] });
  render('sdn-output', data);
});

checkHealth();
