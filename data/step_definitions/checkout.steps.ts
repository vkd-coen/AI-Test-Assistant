import { expect } from '@playwright/test';
import { Given, Then, When } from './fixtures';
import { PASSWORD, USERS } from '../../test-data/users';

Given('I am logged in as the standard user', async ({ loginPage, inventoryPage }) => {
  await loginPage.goto();
  await loginPage.login(USERS.standard, PASSWORD);
  await expect(inventoryPage.title).toHaveText('Products');
});

When('I add {string} to the cart', async ({ inventoryPage }, product: string) => {
  await inventoryPage.addToCart(product);
});

When(
  'I check out with first name {string}, last name {string} and postal code {string}',
  async ({ inventoryPage, cartPage, checkoutPage }, firstName: string, lastName: string, postalCode: string) => {
    await inventoryPage.openCart();
    await cartPage.checkout();
    await checkoutPage.fillInformation({ firstName, lastName, postalCode });
  },
);

When('I finish the order', async ({ checkoutPage }) => {
  await checkoutPage.finish();
});

Then('I see the confirmation {string}', async ({ checkoutPage }, message: string) => {
  await expect(checkoutPage.completeHeader).toHaveText(message);
});

Then('I see the checkout error {string}', async ({ checkoutPage }, message: string) => {
  await expect(checkoutPage.error).toHaveText(message);
});

Then('the cart badge shows {int}', async ({ inventoryPage }, count: number) => {
  await expect(inventoryPage.cartBadge).toHaveText(String(count));
});
