// @vitest-environment jsdom
import React from 'react';
import {render,screen,fireEvent,cleanup} from '@testing-library/react';
import {afterEach,expect,test,vi} from 'vitest';
import App from './App';
afterEach(cleanup);
test('fictional disclaimer, no voice, no uploads or free text',()=>{
  render(<App/>);
  expect(screen.getByRole('status').textContent).toContain('Fictional historical scenario');
  expect(screen.queryByRole('textbox')).toBeNull();
  expect(document.querySelector('input[type=file]')).toBeNull();
  expect(screen.queryByRole('button',{name:/send|voice|bind|quote/i})).toBeNull();
});
test('filter by scenario date',()=>{
  render(<App/>);
  fireEvent.change(screen.getByLabelText('Scenario expiry window'),{target:{value:'30'}});
  expect(screen.getAllByRole('button',{name:'Review brief'})).toHaveLength(1);
});
test('missing document brief and evidence references',()=>{
  render(<App/>);
  fireEvent.click(screen.getAllByRole('button',{name:'Review brief'})[1]);
  expect(screen.getByRole('heading',{name:'Internal draft brief: DEMO-02'})).toBeTruthy();
  expect(screen.getByText(/Document receipt is not recorded/)).toBeTruthy();
  expect(screen.getByText('Current carrier terms and quote')).toBeTruthy();
});
test('coverage question abstains and never invokes network',()=>{
  const fetch=vi.spyOn(globalThis,'fetch').mockRejectedValue(new Error('no network'));
  try{
    render(<App/>);
    fireEvent.change(screen.getByLabelText('Choose a fictional question'),{target:{value:'coverage_demo_03'}});
    expect(screen.getByText(/Abstained:/)).toBeTruthy();
    expect(screen.getByText('No supporting evidence.')).toBeTruthy();
    expect(fetch).not.toHaveBeenCalled();
  } finally {fetch.mockRestore();}
});
