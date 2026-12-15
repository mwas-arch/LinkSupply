namespace LinkSupply.Domain.Enums;

public enum OrderStatus
{
    AwaitingSupplierConfirmation = 0,
    Confirmed = 1,
    AwaitingPayment = 2,
    Processing = 3,
    Shipped = 4,
    Delivered = 5,
    Cancelled = 6
}
