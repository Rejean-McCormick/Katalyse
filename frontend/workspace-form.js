'use strict';
(() => {
  const dialog = document.createElement('dialog');
  dialog.id = 'workspaceCreateDialog';
  dialog.setAttribute('aria-labelledby', 'workspaceCreateTitle');
  dialog.innerHTML = `
    <form id="workspaceCreateForm">
      <div class="dialoghead">
        <h2 id="workspaceCreateTitle">Create a workspace</h2>
        <button type="button" data-close aria-label="Close">×</button>
      </div>
      <p class="muted">Local demo · Project and context references are generated automatically.</p>
      <div class="field">
        <label for="workspaceName">Workspace name</label>
        <input id="workspaceName" required maxlength="120" placeholder="e.g. Materials research" autocomplete="off">
      </div>
      <fieldset class="workspace-studios">
        <legend>Enable Studios</legend>
        <div class="workspace-studio-grid"></div>
      </fieldset>
      <p role="alert" class="workspace-form-error"></p>
      <div class="actions">
        <button type="button" data-close>Cancel</button>
        <button type="submit" class="primary facet-action" data-primary>Create workspace</button>
      </div>
    </form>`;
  document.body.append(dialog);
  const form = dialog.querySelector('form');
  const name = dialog.querySelector('#workspaceName');
  const submit = form.querySelector('[type=submit]');
  const feedback = dialog.querySelector('[role=alert]');
  const grid = dialog.querySelector('.workspace-studio-grid');
  const close = [...dialog.querySelectorAll('[data-close]')];
  let busy = false;
  for (const [key, [title, description]] of Object.entries(studios)) {
    if (key === 'core') continue;
    const label = el('label', undefined, 'workspace-studio-option');
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.name = 'studio';
    checkbox.value = key;
    checkbox.defaultChecked = true;
    const details = el('span');
    details.append(el('strong', title), el('small', description));
    label.append(checkbox, details);
    grid.append(label);
  }
  function setBusy(value) {
    busy = value;
    submit.disabled = value;
    close.forEach(button => button.disabled = value);
  }
  for (const button of close) button.onclick = () => dialog.close();
  dialog.addEventListener('cancel', event => { if (busy) event.preventDefault(); });
  $('newWorkspace').onclick = () => {
    form.reset();
    feedback.textContent = '';
    setBusy(false);
    dialog.showModal();
    name.focus();
  };
  form.onsubmit = async event => {
    event.preventDefault();
    if (busy) return;
    const title = name.value.trim();
    const enabled = [...grid.querySelectorAll('input:checked')].map(input => input.value);
    if (!title || !enabled.length) {
      feedback.textContent = 'Enter a workspace name and select at least one Studio.';
      return;
    }
    setBusy(true);
    feedback.textContent = '';
    let result;
    try {
      result = await api('/api/v1/workspaces', 'POST', {
        project_ref: ref('demo-konnaxion', 'project', 'project-' + id()),
        context_ref: ref('demo-konnaxion', 'context', 'world-demo'),
        enabled_studios: enabled,
        preferences: { display_name: title }
      });
    } catch (err) {
      feedback.textContent = err.message;
      setBusy(false);
      return;
    }
    dialog.close();
    setBusy(false);
    wid = result.id;
    studio = 'overview';
    selected = '';
    try {
      await loadWorkspaces();
      await render();
      notice('Workspace created.');
    } catch (err) {
      notice('Workspace created. Refresh the workspace list to display it. ' + err.message);
    }
  };
})();
