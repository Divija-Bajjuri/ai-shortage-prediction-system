package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.Alert;
import com.divija.ai_shortage_prediction_system.service.AlertService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/alerts")
@CrossOrigin(origins = "*")
public class AlertController {

    @Autowired
    private AlertService service;

    @PostMapping
    public Alert saveAlert(@RequestBody Alert alert) {
        return service.saveAlert(alert);
    }

    @GetMapping
    public List<Alert> getAllAlerts() {
        return service.getAllAlerts();
    }

    @GetMapping("/{id}")
    public Optional<Alert> getAlertById(@PathVariable Long id) {
        return service.getAlertById(id);
    }

    @GetMapping("/status/{status}")
    public List<Alert> getAlertsByStatus(@PathVariable String status) {
        return service.getAlertsByStatus(status);
    }

    @GetMapping("/type/{alertType}")
    public List<Alert> getAlertsByType(@PathVariable String alertType) {
        return service.getAlertsByType(alertType);
    }

    @GetMapping("/state/{stateId}")
    public List<Alert> getAlertsByState(@PathVariable Long stateId) {
        return service.getAlertsByState(stateId);
    }

    @DeleteMapping("/{id}")
    public String deleteAlert(@PathVariable Long id) {
        service.deleteAlert(id);
        return "Alert deleted successfully.";
    }
}