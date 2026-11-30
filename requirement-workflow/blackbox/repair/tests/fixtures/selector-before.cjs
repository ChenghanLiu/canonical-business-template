async function workflow(c) {
  await c.goto('/page');
  c.equal(await c.text({text: 'Staff'}), 'Staff');
  await c.fill({
    label: 'Value',
    fallback: [{css: 'input'}],
    control: {role: 'textbox', name: 'Value'}
  }, 'hello');
  await c.click({
    role: 'button', name: 'Submit',
    fallback: [{css: 'button'}],
    control: {text: 'Submit'}
  });
  await c.expectText({
    css: 'output',
    control: {role: 'status'}
  }, '1');
}
