package com.acme.cart;

public class ItemNotInCartException extends Exception {
    public ItemNotInCartException(String sku) { super("not in cart: " + sku); }
}
