"""Actuarial GLM spend model, catastrophic risk classifier, and decile calibrator."""

from typing import Dict, Any, Tuple
import numpy as np
from scipy.optimize import minimize

class ActuarialSpendGLM:
    """
    Two-Part Hurdle Actuarial Spend Model:
      Part 1 (Frequency): Regularized Logistic Regression for P(Spend > 0 | X)
      Part 2 (Severity):  Log-Link Gamma/Poisson GLM for E[Spend | Spend > 0, X]
    Combined prediction: E[Spend | X] = P(Spend > 0 | X) * E[Spend | Spend > 0, X].
    """

    def __init__(self, l2_reg: float = 1e-3, target_scale: float = 1000.0):
        self.l2_reg = l2_reg
        self.target_scale = target_scale
        self.freq_theta = None
        self.beta = None

    def fit(self, X: np.ndarray, y: np.ndarray, max_iter: int = 250) -> "ActuarialSpendGLM":
        N, D = X.shape
        y_clean = np.maximum(y, 0.0)
        y_has_claim = (y_clean > 0.0).astype(np.float64)

        # Part 1: Logistic probability of any claim
        def freq_obj(th):
            z = np.clip(X @ th, -15.0, 15.0)
            p = 1.0 / (1.0 + np.exp(-z))
            loss = -np.mean(y_has_claim * np.log(p + 1e-12) + (1.0 - y_has_claim) * np.log(1.0 - p + 1e-12))
            loss += 0.5 * self.l2_reg * np.sum(th[1:] ** 2)
            grad = (X.T @ (p - y_has_claim)) / N
            grad[1:] += self.l2_reg * th[1:]
            return loss, grad

        init_th = np.zeros(D, dtype=np.float64)
        pos_rate = np.mean(y_has_claim)
        if 0 < pos_rate < 1:
            init_th[0] = np.log(pos_rate / (1.0 - pos_rate))
        res_f = minimize(freq_obj, init_th, jac=True, method="L-BFGS-B", options={"maxiter": max_iter, "disp": False})
        self.freq_theta = res_f.x

        # Part 2: Log-link severity on positive claimants
        pos_mask = y_clean > 0.0
        X_pos = X[pos_mask] if np.any(pos_mask) else X
        y_pos_scaled = (y_clean[pos_mask] if np.any(pos_mask) else y_clean) / self.target_scale
        N_pos = len(y_pos_scaled)

        def sev_obj(b):
            xb = np.clip(X_pos @ b, -10.0, 12.0)
            mu = np.exp(xb)
            loss = np.mean(mu - y_pos_scaled * xb) + 0.5 * self.l2_reg * np.sum(b[1:] ** 2)
            grad = (X_pos.T @ (mu - y_pos_scaled)) / N_pos
            grad[1:] += self.l2_reg * b[1:]
            return loss, grad

        init_beta = np.zeros(D, dtype=np.float64)
        init_beta[0] = np.log(max(np.mean(y_pos_scaled), 1.0))

        res_s = minimize(
            sev_obj,
            init_beta,
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": max_iter, "disp": False}
        )
        self.beta = res_s.x
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.beta is None or self.freq_theta is None:
            raise ValueError("Model is not fitted yet.")
        z = np.clip(X @ self.freq_theta, -15.0, 15.0)
        p_claim = 1.0 / (1.0 + np.exp(-z))
        xb = np.clip(X @ self.beta, -10.0, 12.0)
        mu_sev = np.exp(xb) * self.target_scale
        return p_claim * mu_sev

    def to_dict(self) -> Dict[str, Any]:
        return {
            "l2_reg": self.l2_reg,
            "target_scale": self.target_scale,
            "freq_theta": self.freq_theta.tolist() if self.freq_theta is not None else None,
            "beta": self.beta.tolist() if self.beta is not None else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ActuarialSpendGLM":
        model = cls(l2_reg=data["l2_reg"], target_scale=data["target_scale"])
        if data.get("freq_theta") is not None:
            model.freq_theta = np.array(data["freq_theta"], dtype=np.float64)
        if data.get("beta") is not None:
            model.beta = np.array(data["beta"], dtype=np.float64)
        return model

class CatastrophicRiskClassifier:
    """
    Regularized Logistic Regression classifier for high-cost catastrophic risk (spend >= 150,000 NGN).
    P(HighRisk = 1 | X) = 1 / (1 + exp(-X * theta)).
    """

    def __init__(self, l2_reg: float = 1e-3):
        self.l2_reg = l2_reg
        self.theta = None

    def fit(self, X: np.ndarray, y: np.ndarray, max_iter: int = 200) -> "CatastrophicRiskClassifier":
        N, D = X.shape
        y_binary = (y > 0).astype(np.float64)

        def objective(th):
            z = np.clip(X @ th, -15.0, 15.0)
            p = 1.0 / (1.0 + np.exp(-z))
            # Binary cross entropy with numerical stability
            loss = -np.mean(y_binary * np.log(p + 1e-12) + (1.0 - y_binary) * np.log(1.0 - p + 1e-12))
            loss += 0.5 * self.l2_reg * np.sum(th[1:] ** 2)

            grad = (X.T @ (p - y_binary)) / N
            grad[1:] += self.l2_reg * th[1:]
            return loss, grad

        init_theta = np.zeros(D, dtype=np.float64)
        pos_rate = np.mean(y_binary)
        if 0 < pos_rate < 1:
            init_theta[0] = np.log(pos_rate / (1.0 - pos_rate))

        res = minimize(
            objective,
            init_theta,
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": max_iter, "disp": False}
        )
        self.theta = res.x
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.theta is None:
            raise ValueError("Classifier is not fitted yet.")
        z = np.clip(X @ self.theta, -15.0, 15.0)
        return 1.0 / (1.0 + np.exp(-z))

    def predict(self, X: np.ndarray, threshold: float = 0.15) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "l2_reg": self.l2_reg,
            "theta": self.theta.tolist() if self.theta is not None else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CatastrophicRiskClassifier":
        clf = cls(l2_reg=data["l2_reg"])
        if data.get("theta") is not None:
            clf.theta = np.array(data["theta"], dtype=np.float64)
        return clf

class RiskDecileCalibrator:
    """Calibrates model predictions into 10 actuarial risk deciles based on training quantiles."""

    def __init__(self, thresholds: list = None):
        self.thresholds = thresholds

    def fit(self, y_pred: np.ndarray) -> "RiskDecileCalibrator":
        # Calculate 9 quantile cut points for deciles 1 to 10
        percentiles = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        self.thresholds = [float(np.percentile(y_pred, p)) for p in percentiles]
        return self

    def predict_decile(self, score: float) -> int:
        if self.thresholds is None:
            return 5
        for idx, cutoff in enumerate(self.thresholds, 1):
            if score <= cutoff:
                return idx
        return 10

    def to_dict(self) -> Dict[str, Any]:
        return {"thresholds": self.thresholds}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RiskDecileCalibrator":
        return cls(thresholds=data.get("thresholds"))
