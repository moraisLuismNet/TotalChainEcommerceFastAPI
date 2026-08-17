from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Optional


def _num(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def user_dto(user: Any, has_active_cart: Optional[bool] = None) -> Dict[str, Any]:
    return {
        "Email": user.Email,
        "Name": user.Name,
        "Role": user.Role,
        "CartId": user.CartId,
        "Address": user.Address or None,
        "PhoneNumber": user.PhoneNumber or None,
    }


def product_dto(row: Any) -> Dict[str, Any]:
    stock = getattr(row, "TotalStock", None)
    return {
        "Id": row.Id,
        "Code": row.Code,
        "Name": row.Name,
        "Description": getattr(row, "Description", None) or None,
        "ImageProduct": getattr(row, "ImageProduct", None) or None,
        "ReferenceId": row.ReferenceId,
        "ReferenceName": getattr(row, "ReferenceName", None),
        "SubCategoryName": getattr(row, "SubCategoryName", None),
        "CategoryName": getattr(row, "CategoryName", None),
        "UnitPrice": _num(row.UnitPrice),
        "CostPrice": _num(row.CostPrice),
        "MinStock": row.MinStock if row.MinStock is not None else 5,
        "Stock": _num(stock) if stock is not None else None,
        "IsActive": row.IsActive,
    }


def category_dto(category: Any, subcategory_count: Optional[int] = None) -> Dict[str, Any]:
    return {
        "Id": category.Id,
        "Name": category.Name,
        "Description": getattr(category, "Description", None) or None,
        "IsActive": category.IsActive,
        "CreatedAt": isoformat(getattr(category, "CreatedAt", None)),
        "UpdatedAt": isoformat(getattr(category, "UpdatedAt", None)),
        "SubCategoryCount": subcategory_count,
    }


def sub_category_dto(subcategory: Any, reference_count: Optional[int] = None) -> Dict[str, Any]:
    return {
        "Id": subcategory.Id,
        "Name": subcategory.Name,
        "Description": getattr(subcategory, "Description", None) or None,
        "CategoryId": subcategory.CategoryId,
        "IsActive": subcategory.IsActive,
        "CategoryName": getattr(subcategory, "CategoryName", None),
        "CreatedAt": isoformat(getattr(subcategory, "CreatedAt", None)),
        "UpdatedAt": isoformat(getattr(subcategory, "UpdatedAt", None)),
        "ReferenceCount": reference_count,
    }


def reference_dto(reference: Any, product_count: Optional[int] = None) -> Dict[str, Any]:
    return {
        "Id": reference.Id,
        "Name": reference.Name,
        "Description": getattr(reference, "Description", None) or None,
        "SubCategoryId": reference.SubCategoryId,
        "SubCategoryName": getattr(reference, "SubCategoryName", None),
        "IsActive": reference.IsActive,
        "CreatedAt": isoformat(getattr(reference, "CreatedAt", None)),
        "UpdatedAt": isoformat(getattr(reference, "UpdatedAt", None)),
        "ProductCount": product_count,
    }


def cart_detail_dto(detail: Any) -> Dict[str, Any]:
    return {
        "IdCartDetail": detail.IdCartDetail,
        "CartId": detail.CartId,
        "ProductId": detail.ProductId,
        "Amount": detail.Amount,
        "Price": _num(detail.Price),
        "Total": _num(Decimal(_num(detail.Price) or 0) * detail.Amount),
        "ProductName": getattr(detail, "ProductName", None),
        "ProductCode": getattr(detail, "ProductCode", None),
        "ImageProduct": getattr(detail, "ImageProduct", None),
    }


def cart_dto(cart: Any) -> Dict[str, Any]:
    details = getattr(cart, "CartDetails", None) or []
    return {
        "IdCart": cart.IdCart,
        "UserEmail": cart.UserEmail,
        "TotalPrice": _num(cart.TotalPrice),
        "Enabled": cart.Enabled,
        "CartDetails": [cart_detail_dto(detail) for detail in details],
    }


def order_detail_dto(detail: Any) -> Dict[str, Any]:
    product = getattr(detail, "Product", None)
    return {
        "IdOrderDetail": detail.IdOrderDetail,
        "OrderId": detail.OrderId,
        "ProductId": detail.ProductId,
        "Amount": detail.Amount,
        "Price": _num(detail.Price),
        "Total": _num(Decimal(_num(detail.Price) or 0) * detail.Amount),
        "ProductName": getattr(detail, "ProductName", None),
        "ProductCode": getattr(detail, "ProductCode", None),
        "Product": (
            {"Id": product.Id, "Name": product.Name, "Code": product.Code, "UnitPrice": _num(product.UnitPrice)}
            if product is not None
            else None
        ),
    }


def order_dto(order: Any) -> Dict[str, Any]:
    details = getattr(order, "OrderDetails", None) or []
    return {
        "IdOrder": order.IdOrder,
        "OrderDate": isoformat(order.OrderDate),
        "PaymentMethod": order.PaymentMethod,
        "Total": _num(order.Total),
        "UserEmail": order.UserEmail,
        "CartId": order.CartId,
        "Status": order.Status,
        "OrderDetails": [order_detail_dto(detail) for detail in details],
    }


ORIGIN_LATITUDE = 40.4817
ORIGIN_LONGITUDE = -3.3644


def shipment_dto(shipment: Any) -> Dict[str, Any]:
    return {
        "Id": shipment.Id,
        "OrderId": shipment.OrderId,
        "TrackingNumber": shipment.TrackingNumber,
        "Status": shipment.Status,
        "CreatedAt": isoformat(shipment.CreatedAt),
        "OutForDeliveryAt": isoformat(getattr(shipment, "OutForDeliveryAt", None)),
        "InTransitAt": isoformat(getattr(shipment, "InTransitAt", None)),
        "DeliveredAt": isoformat(getattr(shipment, "DeliveredAt", None)),
        "OriginAddress": shipment.OriginAddress,
        "DestinationAddress": shipment.DestinationAddress,
        "OriginLatitude": shipment.OriginLatitude,
        "OriginLongitude": shipment.OriginLongitude,
        "DestinationLatitude": shipment.DestinationLatitude,
        "DestinationLongitude": shipment.DestinationLongitude,
        "currentLatitude": getattr(shipment, "currentLatitude", None) or ORIGIN_LATITUDE,
        "currentLongitude": getattr(shipment, "currentLongitude", None) or ORIGIN_LONGITUDE,
        "UserEmail": shipment.UserEmail,
    }


def stock_dto(stock: Any) -> Dict[str, Any]:
    return {
        "Id": stock.Id,
        "ProductId": stock.ProductId,
        "Quantity": stock.Quantity,
        "Warehouse": stock.Warehouse,
        "CreatedBy": stock.CreatedBy,
        "UpdatedBy": getattr(stock, "UpdatedBy", None),
    }


def kardex_dto(kardex: Any) -> Dict[str, Any]:
    return {
        "Id": kardex.Id,
        "ProductId": kardex.ProductId,
        "Date": isoformat(kardex.Date),
        "MovementType": kardex.MovementType,
        "Quantity": kardex.Quantity,
        "StockBefore": kardex.StockBefore,
        "StockAfter": kardex.StockAfter,
    }


def audit_log_dto(audit_log: Any) -> Dict[str, Any]:
    return {
        "Id": audit_log.Id,
        "EntityName": audit_log.EntityName,
        "EntityId": audit_log.EntityId,
        "Action": audit_log.Action,
        "OldValues": audit_log.OldValues,
        "NewValues": audit_log.NewValues,
        "ChangedBy": audit_log.ChangedBy,
        "ChangedAt": isoformat(audit_log.ChangedAt),
    }


def email_queue_dto(queue: Any) -> Dict[str, Any]:
    return {
        "IdEmailQueue": queue.IdEmailQueue,
        "ToEmail": queue.ToEmail,
        "Subject": queue.Subject,
        "Body": queue.Body,
        "EmailType": queue.EmailType,
        "ScheduledSendTime": isoformat(queue.ScheduledSendTime),
        "SentAt": isoformat(queue.SentAt),
        "ErrorMessage": queue.ErrorMessage,
        "CreatedAt": isoformat(queue.CreatedAt),
        "OrderId": queue.OrderId,
    }


def notification_dto(queue: Any) -> Dict[str, Any]:
    return {
        "NotificationQueueId": queue.NotificationQueueId,
        "PhoneNumber": queue.PhoneNumber,
        "Message": queue.Message,
        "OrderId": queue.OrderId,
        "Status": queue.Status,
        "RetryCount": queue.RetryCount,
        "ErrorMessage": queue.ErrorMessage,
        "CreatedAt": isoformat(queue.CreatedAt),
        "SentAt": isoformat(queue.SentAt),
        "ScheduledAt": isoformat(queue.ScheduledAt),
    }


def isoformat(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)