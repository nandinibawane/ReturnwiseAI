
import { useState } from "react";
import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  // Chatbot states
  const [complaint, setComplaint] = useState("");
  const [sessionId] = useState(() => crypto.randomUUID());
  const [messages, setMessages] = useState([
    {
      sender: "bot",
      text: "Hello! Welcome to ReturnWise AI. How can I assist you today?"
    }
  ]);
  const [loading, setLoading] = useState(false);

  // Order tracking states
  const [orderId, setOrderId] = useState("");
  const [orderDetails, setOrderDetails] = useState(null);
  const [orderLoading, setOrderLoading] = useState(false);
  const [orderError, setOrderError] = useState("");

  // Return eligibility states
  const [returnOrderId, setReturnOrderId] = useState("");
  const [eligibilityResult, setEligibilityResult] = useState(null);
  const [eligibilityLoading, setEligibilityLoading] = useState(false);
  const [eligibilityError, setEligibilityError] = useState("");

  // Return request states
  const [requestOrderId, setRequestOrderId] = useState("");
  const [returnReason, setReturnReason] = useState("");
  const [requestResult, setRequestResult] = useState(null);
  const [requestLoading, setRequestLoading] = useState(false);
  const [requestError, setRequestError] = useState("");

  // Refund tracking states
  const [refundOrderId, setRefundOrderId] = useState("");
  const [refundDetails, setRefundDetails] = useState(null);
  const [refundLoading, setRefundLoading] = useState(false);
  const [refundError, setRefundError] = useState("");

  // Common chatbot API function
  async function sendChatMessage(userMessage) {
    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        complaint: userMessage,
        session_id: sessionId
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Chat request failed.");
    }

    return data;
  }

  // Add bot response, including selectable orders
  function addBotMessage(data) {
    setMessages((previous) => [
      ...previous,
      {
        sender: "bot",
        text: data.response,
        options: Array.isArray(data.options) ? data.options : [],
        orders: Array.isArray(data.orders) ? data.orders : [],
        status: data.status,
        intent: data.intent,
        source: data.source
      }
    ]);
  }

  // Chatbot
  async function handleSend() {
    if (!complaint.trim() || loading) return;

    const currentComplaint = complaint.trim();

    setMessages((previous) => [
      ...previous,
      { sender: "user", text: currentComplaint }
    ]);

    setComplaint("");
    setLoading(true);

    try {
      const data = await sendChatMessage(currentComplaint);
      addBotMessage(data);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          sender: "bot",
          text: error.message || "Unable to connect to the server."
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  // Send clarification/category option
  async function handleOptionClick(option) {
    if (loading) return;

    setMessages((previous) => [
      ...previous,
      { sender: "user", text: option }
    ]);

    setLoading(true);

    try {
      const data = await sendChatMessage(option);
      addBotMessage(data);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          sender: "bot",
          text: error.message || "Unable to connect to the server."
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  // Select an order returned by the backend
  async function handleOrderSelect(order) {
    if (loading) return;

    const selectedOrderId = String(order.order_id);

    setMessages((previous) => [
      ...previous,
      {
        sender: "user",
        text: `I select Order #${selectedOrderId}`
      }
    ]);

    setLoading(true);

    try {
      const data = await sendChatMessage(selectedOrderId);
      addBotMessage(data);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          sender: "bot",
          text: error.message || "Unable to select this order."
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  // Order tracking
  async function handleOrderLookup() {
    if (!orderId.trim()) {
      setOrderError("Please enter an order ID.");
      return;
    }

    setOrderLoading(true);
    setOrderError("");
    setOrderDetails(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/orders/${orderId}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Order not found. Please check your order ID."
        );
      }

      setOrderDetails(data);
    } catch (error) {
      setOrderError(error.message);
    } finally {
      setOrderLoading(false);
    }
  }

  // Return eligibility
  async function handleReturnEligibility() {
    if (!returnOrderId.trim()) {
      setEligibilityError("Please enter an order ID.");
      return;
    }

    setEligibilityLoading(true);
    setEligibilityError("");
    setEligibilityResult(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/returns/check/${returnOrderId}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to check eligibility.");
      }

      setEligibilityResult(data);
    } catch (error) {
      setEligibilityError(error.message);
    } finally {
      setEligibilityLoading(false);
    }
  }

  // Submit return request
  async function handleReturnRequest() {
    if (!requestOrderId.trim()) {
      setRequestError("Please enter your order ID.");
      return;
    }

    if (!returnReason.trim()) {
      setRequestError("Please enter a reason for returning the product.");
      return;
    }

    setRequestLoading(true);
    setRequestError("");
    setRequestResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/returns/request",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            order_id: Number(requestOrderId),
            return_reason: returnReason.trim()
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail?.message ||
          data.detail ||
          "Unable to submit return request."
        );
      }

      setRequestResult(data);
      setReturnReason("");
    } catch (error) {
      setRequestError(error.message);
    } finally {
      setRequestLoading(false);
    }
  }

  // Refund tracking
  async function handleRefundTracking() {
    if (!refundOrderId.trim()) {
      setRefundError("Please enter an order ID.");
      return;
    }

    setRefundLoading(true);
    setRefundError("");
    setRefundDetails(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/refunds/${refundOrderId}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to fetch refund details."
        );
      }

      setRefundDetails(data);
    } catch (error) {
      setRefundError(error.message);
    } finally {
      setRefundLoading(false);
    }
  }

  // Display chatbot messages
  function renderMessage(message) {
    if (typeof message.text === "string") {
      return message.text;
    }

    if (message.text && typeof message.text === "object") {
      const refund = message.text;

      return (
        <div className="refund-chat-card">
          <strong>{refund.message || "Refund Details"}</strong>
          <p><b>Refund ID:</b> {refund.refund_id}</p>
          <p><b>Order ID:</b> {refund.order_id}</p>
          <p>
            <b>Refund Amount:</b>{" "}
            ₹{Number(refund.refund_amount).toLocaleString("en-IN")}
          </p>
          <p><b>Refund Status:</b> {refund.refund_status}</p>
          <p><b>Refund Date:</b> {refund.refund_date}</p>
        </div>
      );
    }

    return "No response received.";
  }

  const menuItems = [
    { name: "Dashboard", icon: "▦" },
    { name: "AI Chatbot", icon: "✧" },
    { name: "Track Order", icon: "📦" },
    { name: "Return Eligibility", icon: "✓" },
    { name: "Submit Return", icon: "↩" },
    { name: "Track Refund", icon: "₹" }
  ];

  return (
    <div className="dashboard-layout">

      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">R</div>
          <div>
            <h2>ReturnWise AI</h2>
            <p>Smart Shopping Support</p>
          </div>
        </div>

        <p className="menu-heading">MAIN MENU</p>

        <nav className="sidebar-menu">
          {menuItems.map((item) => (
            <button
              key={item.name}
              className={`sidebar-item ${
                activePage === item.name ? "active" : ""
              }`}
              onClick={() => setActivePage(item.name)}
            >
              <span className="menu-icon">{item.icon}</span>
              {item.name}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <p>ReturnWise AI</p>
          <span>Customer Support Assistant</span>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="top-header">
          <div>
            <h1>{activePage}</h1>
            <p>Welcome to your intelligent shopping support center.</p>
          </div>
          <div className="header-status">
            <span className="status-dot"></span>
            Support Portal
          </div>
        </header>

        {/* DASHBOARD */}
        {activePage === "Dashboard" && (
          <section className="page-content">
            <div className="welcome-banner">
              <div>
                <h2>Welcome to ReturnWise AI!</h2>
                <p>
                  Manage your orders, returns and refunds
                  with intelligent customer support.
                </p>
              </div>
              <span className="welcome-icon">✧</span>
            </div>

            <h2 className="section-title">Your Support Services</h2>

            <div className="dashboard-cards">
              {[
                {
                  name: "AI Chatbot",
                  description: "Get help with complaints and queries.",
                  icon: "✧"
                },
                {
                  name: "Track Order",
                  description: "Check your order and delivery status.",
                  icon: "📦"
                },
                {
                  name: "Return Eligibility",
                  description: "Check whether your product can be returned.",
                  icon: "✓"
                },
                {
                  name: "Submit Return",
                  description: "Submit a return request for your order.",
                  icon: "↩"
                },
                {
                  name: "Track Refund",
                  description: "Check your refund amount and status.",
                  icon: "₹"
                }
              ].map((card) => (
                <button
                  key={card.name}
                  className="dashboard-card"
                  onClick={() => setActivePage(card.name)}
                >
                  <span className="card-icon">{card.icon}</span>
                  <h3>{card.name}</h3>
                  <p>{card.description}</p>
                  <span className="card-link">Open service →</span>
                </button>
              ))}
            </div>
          </section>
        )}

        {/* AI CHATBOT */}
        {activePage === "AI Chatbot" && (
          <section className="page-content">
            <div className="feature-panel">
              <h2>AI Shopping Assistant</h2>
              <p>
                Describe your problem naturally. You can ask about
                orders, delivery, returns, payments or refunds.
              </p>

              <div className="chat-box">
                {messages.map((message, index) => (
                  <div
                    key={index}
                    className={`message ${message.sender}`}
                  >
                    {renderMessage(message)}

                    {/* CLARIFICATION AND CATEGORY OPTIONS */}
                    {message.sender === "bot" &&
                      Array.isArray(message.options) &&
                      message.options.length > 0 && (
                        <div className="chat-options">
                          {message.options.map((option) => (
                            <button
                              key={option}
                              type="button"
                              className="chat-option-button"
                              onClick={() => handleOptionClick(option)}
                              disabled={loading}
                            >
                              {option}
                            </button>
                          ))}
                        </div>
                      )}

                    {/* CUSTOMER ORDER SELECTION */}
                    {message.sender === "bot" &&
                      Array.isArray(message.orders) &&
                      message.orders.length > 0 && (
                        <div className="chat-options order-options">
                          {message.orders.map((order) => (
                            <div
                              key={order.order_id}
                              className="order-selection-card"
                            >
                              <h4>Order #{order.order_id}</h4>

                              <p>
                                <b>Product ID:</b> {order.product_id}
                              </p>
                              <p>
                                <b>Product Name:</b> {order.product_name}
                              </p>
                              <p>
                                <b>Order Status:</b> {order.order_status}
                              </p>

                              <button
                                type="button"
                                className="chat-option-button"
                                onClick={() => handleOrderSelect(order)}
                                disabled={loading}
                              >
                                Select Order
                              </button>
                            </div>
                          ))}
                        </div>
                      )}
                  </div>
                ))}

                {loading && (
                  <div className="message bot">
                    Analysing your complaint...
                  </div>
                )}
              </div>

              <div className="input-area">
                <input
                  type="text"
                  placeholder="Type your complaint here..."
                  value={complaint}
                  onChange={(event) => setComplaint(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") handleSend();
                  }}
                  disabled={loading}
                />

                <button
                  onClick={handleSend}
                  disabled={loading || !complaint.trim()}
                >
                  {loading ? "Processing..." : "Send"}
                </button>
              </div>
            </div>
          </section>
        )}

        {/* TRACK ORDER */}
        {activePage === "Track Order" && (
          <section className="page-content">
            <div className="feature-panel">
              <h2>Track Your Order</h2>
              <p>Enter your order ID to view order information.</p>

              <div className="form-row">
                <input
                  type="number"
                  placeholder="Enter your Order ID"
                  value={orderId}
                  onChange={(event) => setOrderId(event.target.value)}
                />
                <button onClick={handleOrderLookup} disabled={orderLoading}>
                  {orderLoading ? "Searching..." : "Track Order"}
                </button>
              </div>

              {orderError && <p className="error-message">{orderError}</p>}

              {orderDetails && (
                <div className="result-card">
                  <h3>Order Details</h3>
                  <p><b>Order ID:</b> {orderDetails.order_id}</p>
                  <p><b>Product ID:</b> {orderDetails.product_id}</p>
                  <p>
                    <b>Order Date:</b>{" "}
                    {String(orderDetails.order_date).slice(0, 10)}
                  </p>
                  <p>
                    <b>Delivery Date:</b>{" "}
                    {orderDetails.delivery_date
                      ? String(orderDetails.delivery_date).slice(0, 10)
                      : "Not delivered yet"}
                  </p>
                  <p><b>Order Status:</b> {orderDetails.order_status}</p>
                  <p><b>Payment Status:</b> {orderDetails.payment_status}</p>
                </div>
              )}
            </div>
          </section>
        )}

        {/* RETURN ELIGIBILITY */}
        {activePage === "Return Eligibility" && (
          <section className="page-content">
            <div className="feature-panel">
              <h2>Check Return Eligibility</h2>
              <p>Check whether your order qualifies for a return.</p>

              <div className="form-row">
                <input
                  type="number"
                  placeholder="Enter your Order ID"
                  value={returnOrderId}
                  onChange={(event) => setReturnOrderId(event.target.value)}
                />
                <button
                  onClick={handleReturnEligibility}
                  disabled={eligibilityLoading}
                >
                  {eligibilityLoading ? "Checking..." : "Check Eligibility"}
                </button>
              </div>

              {eligibilityError && (
                <p className="error-message">{eligibilityError}</p>
              )}

              {eligibilityResult && (
                <div className="result-card">
                  <h3>
                    {eligibilityResult.eligible
                      ? "Return Eligible"
                      : "Return Not Eligible"}
                  </h3>
                  <p><b>Reason:</b> {eligibilityResult.reason}</p>

                  {eligibilityResult.product && (
                    <p><b>Product:</b> {eligibilityResult.product}</p>
                  )}

                  {eligibilityResult.days_since_delivery !== undefined && (
                    <p>
                      <b>Days Since Delivery:</b>{" "}
                      {eligibilityResult.days_since_delivery}
                    </p>
                  )}

                  {eligibilityResult.return_window_days !== undefined && (
                    <p>
                      <b>Return Window:</b>{" "}
                      {eligibilityResult.return_window_days} days
                    </p>
                  )}

                  {eligibilityResult.conditions && (
                    <p>
                      <b>Conditions:</b> {eligibilityResult.conditions}
                    </p>
                  )}

                  {eligibilityResult.refund_available !== undefined && (
                    <p>
                      <b>Refund Available:</b>{" "}
                      {eligibilityResult.refund_available ? "Yes" : "No"}
                    </p>
                  )}
                </div>
              )}
            </div>
          </section>
        )}

        {/* SUBMIT RETURN */}
        {activePage === "Submit Return" && (
          <section className="page-content">
            <div className="feature-panel">
              <h2>Submit Return Request</h2>
              <p>Submit a return request for an eligible order.</p>

              <div className="form-column">
                <input
                  type="number"
                  placeholder="Enter your Order ID"
                  value={requestOrderId}
                  onChange={(event) => setRequestOrderId(event.target.value)}
                />

                <textarea
                  placeholder="Enter your reason for return"
                  value={returnReason}
                  onChange={(event) => setReturnReason(event.target.value)}
                  rows={4}
                />

                <button
                  onClick={handleReturnRequest}
                  disabled={requestLoading}
                >
                  {requestLoading ? "Submitting..." : "Submit Return Request"}
                </button>
              </div>

              {requestError && (
                <p className="error-message">{requestError}</p>
              )}

              {requestResult && (
                <div className="result-card">
                  <h3>Return Request Submitted!</h3>
                  <p><b>Request ID:</b> {requestResult.request_id}</p>
                  <p><b>Order ID:</b> {requestResult.order_id}</p>
                  <p><b>Reason:</b> {requestResult.return_reason}</p>
                  <p><b>Status:</b> {requestResult.request_status}</p>
                  <p>{requestResult.message}</p>
                </div>
              )}
            </div>
          </section>
        )}

        {/* TRACK REFUND */}
        {activePage === "Track Refund" && (
          <section className="page-content">
            <div className="feature-panel">
              <h2>Track Your Refund</h2>
              <p>Check the amount and current status of your refund.</p>

              <div className="form-row">
                <input
                  type="number"
                  placeholder="Enter your Order ID"
                  value={refundOrderId}
                  onChange={(event) => setRefundOrderId(event.target.value)}
                />
                <button
                  onClick={handleRefundTracking}
                  disabled={refundLoading}
                >
                  {refundLoading ? "Checking..." : "Track Refund"}
                </button>
              </div>

              {refundError && (
                <p className="error-message">{refundError}</p>
              )}

              {refundDetails && (
                <div className="result-card">
                  <h3>Refund Details</h3>
                  <p><b>Refund ID:</b> {refundDetails.refund_id}</p>
                  <p><b>Order ID:</b> {refundDetails.order_id}</p>
                  <p><b>Request ID:</b> {refundDetails.request_id}</p>
                  <p>
                    <b>Refund Amount:</b>{" "}
                    ₹{Number(refundDetails.refund_amount).toLocaleString("en-IN")}
                  </p>
                  <p><b>Refund Status:</b> {refundDetails.refund_status}</p>
                  <p>
                    <b>Refund Date:</b>{" "}
                    {refundDetails.refund_date
                      ? String(refundDetails.refund_date).slice(0, 10)
                      : "Not processed yet"}
                  </p>
                </div>
              )}
            </div>
          </section>
        )}

      </main>
    </div>
  );
}

export default App;
