const output = document.querySelector('#shortcut-certificate');
async function renderCertificate(output) {
  try {
    const response = await fetch(new URL('./awm-certificate.json', import.meta.url));
    if (!response.ok) throw new Error('certificate unavailable');
    const data = await response.json();
    if (data.case !== 'synthetic-budget-shortcut' || data.budget !== 1 ||
        typeof data.old !== 'string' || typeof data.updated !== 'string' ||
        typeof data.unchecked !== 'string' || typeof data.replayHeldOut !== 'boolean' ||
        !Number.isInteger(data.revision)) {
      throw new Error('certificate out of sync');
    }
    const link = document.createElement('a');
    link.href = 'awm-certificate.json';
    link.textContent = 'Lean 计算结果';
    output.replaceChildren(
      `未经独验：${data.unchecked}。旧模型：${data.old}。修订到模型 ${data.revision} 后：${data.updated}。同一试探算留出验证：${data.replayHeldOut ? '是' : '否'}。 `, link
    );
  } catch {
    // Keep the static explanation if enhancement fails.
  }
}

// Loading the independent proof must not postpone the graph's event handlers.
if (output) void renderCertificate(output);
