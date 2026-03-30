import {beforeEach, describe, expect, it} from 'vitest';
import {createPinia, setActivePinia} from 'pinia';
import {useLineItemFormStore} from '../lineItemFormStore';
import {
  EXAMPLE_INV_LINE_ITEM
} from '../../components/__tests__/InvLineItemForm.spec';

describe('Counter Store', () => {
  beforeEach(() => {
    // creates a fresh pinia and make it active so it's automatically picked
    // up by any useStore() call without having to pass it to it:
    // `useStore(pinia)`
    setActivePinia(createPinia());
  });

  it('should return item', () => {
    const store = useLineItemFormStore;
    const initialItem = EXAMPLE_INV_LINE_ITEM();
    store.item = initialItem;
    expect(store.itemValue).toEqual(initialItem);
  });

  it('should not calculate lineTotal', () => {
    const store = useLineItemFormStore;
    const initialItem = EXAMPLE_INV_LINE_ITEM();
    store.item = initialItem;
    store.formChanged();
    store.item.unitPrice = 721.22;
    store.item.qty = 212;
    expect(store.itemValue?.lineTot).toEqual(721.22 * 212);
  });
});
