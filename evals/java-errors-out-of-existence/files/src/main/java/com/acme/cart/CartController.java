package com.acme.cart;

public class CartController {
    private final Cart cart;

    public CartController(Cart cart) { this.cart = cart; }

    public String onRemoveClicked(String sku) {
        try {
            cart.remove(sku);
            return "ok";
        } catch (ItemNotInCartException e) {
            return "ok"; // already gone, nothing to do
        }
    }

    public int badgeCount(String sku) {
        try {
            return cart.quantityOf(sku);
        } catch (ItemNotInCartException e) {
            return 0;
        }
    }

    public String onMinusClicked(String sku) {
        try {
            cart.decrease(sku, 1);
            return "ok";
        } catch (ItemNotInCartException | InvalidQuantityException e) {
            return "ok";
        }
    }
}
