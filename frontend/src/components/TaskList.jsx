import React, { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import {
  Container,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemText,
  CircularProgress,
  Box,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
  Alert,
} from "@mui/material";

const TaskList = () => {
  const { user } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [openCreateDialog, setOpenCreateDialog] = useState(false);
  const [newTask, setNewTask] = useState({
    title: "",
    description: "",
    status: "New",
    priority: "Medium",
    project_id: null,
    tag_ids: [],
  });
  const [projects, setProjects] = useState([]);
  const [tags, setTags] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [tasksResponse, projectsResponse, tagsResponse] = await Promise.all([
          api.get("/tasks/"),
          api.get("/projects/"),
          api.get("/tags/"),
        ]);
        
        let tasksData = [];
        if (Array.isArray(tasksResponse.data)) {
          tasksData = tasksResponse.data;
        } else if (tasksResponse.data.results) {
          tasksData = tasksResponse.data.results;
        } else {
          tasksData = [];
        }
        
        setTasks(tasksData);
        setProjects(projectsResponse.data);
        setTags(tagsResponse.data);
      } catch (err) {
        console.error("Fetch error:", err);
        setError("Не удалось загрузить данные");
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const handleCreateTask = async () => {
    try {
      const response = await api.post("/tasks/", newTask);
      setTasks([response.data, ...tasks]);
      setOpenCreateDialog(false);
      setNewTask({
        title: "",
        description: "",
        status: "New",
        priority: "Medium",
        project_id: null,
        tag_ids: [],
      });
      setError("");
    } catch (err) {
      console.error("Create error:", err);
      const errorMessage = err.response?.data?.detail || 
                          err.response?.data?.title?.[0] ||
                          "Не удалось создать задачу";
      setError(errorMessage);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case "Completed": return "success";
      case "InProgress": return "primary";
      default: return "default";
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case "High": return "error";
      case "Medium": return "warning";
      default: return "default";
    }
  };

  const getStatusLabel = (status) => {
    switch (status) {
      case "New": return "Новая";
      case "InProgress": return "В работе";
      case "Completed": return "Выполнена";
      default: return status;
    }
  };

  const getPriorityLabel = (priority) => {
    switch (priority) {
      case "Low": return "Низкий";
      case "Medium": return "Средний";
      case "High": return "Высокий";
      default: return priority;
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Container maxWidth="md">
      <Typography variant="h4" gutterBottom sx={{ mt: 4 }}>
        Список задач
      </Typography>
      
      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError("")}>
          {error}
        </Alert>
      )}
      
      <Button
        variant="contained"
        color="primary"
        onClick={() => setOpenCreateDialog(true)}
        sx={{ mb: 2 }}
      >
        Создать задачу
      </Button>
      
      <Paper elevation={3} sx={{ p: 2 }}>
        {tasks.length === 0 ? (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography color="textSecondary">
              У вас пока нет задач. Создайте первую задачу!
            </Typography>
          </Box>
        ) : (
          <List>
            {tasks.map((task) => (
              <ListItem key={task.id} divider alignItems="flex-start">
                <ListItemText
                  primary={
                    <Typography variant="h6" component="div">
                      {task.title}
                    </Typography>
                  }
                  secondary={
                    // ИСПРАВЛЕНО: убираем Box, используем только React.Fragment
                    <React.Fragment>
                      <Typography
                        component="span"
                        variant="body2"
                        color="text.primary"
                        sx={{ display: 'block', mb: 1 }}
                      >
                        {task.description || "Описание отсутствует"}
                      </Typography>
                      <Box
                        component="span"
                        sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', alignItems: 'center' }}
                      >
                        <Chip
                          label={getStatusLabel(task.status)}
                          size="small"
                          color={getStatusColor(task.status)}
                        />
                        <Chip
                          label={getPriorityLabel(task.priority)}
                          size="small"
                          color={getPriorityColor(task.priority)}
                        />
                        {task.project && (
                          <Chip
                            label={task.project.name}
                            size="small"
                            variant="outlined"
                          />
                        )}
                        {task.tags && task.tags.map((tag) => (
                          <Chip
                            key={tag.id}
                            label={tag.name}
                            size="small"
                            variant="outlined"
                          />
                        ))}
                      </Box>
                    </React.Fragment>
                  }
                />
              </ListItem>
            ))}
          </List>
        )}
      </Paper>

      {/* Диалог создания задачи */}
      <Dialog
        open={openCreateDialog}
        onClose={() => setOpenCreateDialog(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Создать новую задачу</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            id="title"
            name="title"
            label="Заголовок"
            fullWidth
            required
            value={newTask.title}
            onChange={(e) =>
              setNewTask({
                ...newTask,
                title: e.target.value,
              })
            }
          />
          <TextField
            margin="dense"
            id="description"
            name="description"
            label="Описание"
            fullWidth
            multiline
            rows={4}
            value={newTask.description}
            onChange={(e) =>
              setNewTask({
                ...newTask,
                description: e.target.value,
              })
            }
          />
          <FormControl fullWidth margin="dense">
            <InputLabel>Статус</InputLabel>
            <Select
              value={newTask.status}
              onChange={(e) =>
                setNewTask({
                  ...newTask,
                  status: e.target.value,
                })
              }
              label="Статус"
            >
              <MenuItem value="New">Новая</MenuItem>
              <MenuItem value="InProgress">В работе</MenuItem>
              <MenuItem value="Completed">Выполнена</MenuItem>
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense">
            <InputLabel>Приоритет</InputLabel>
            <Select
              value={newTask.priority}
              onChange={(e) =>
                setNewTask({
                  ...newTask,
                  priority: e.target.value,
                })
              }
              label="Приоритет"
            >
              <MenuItem value="Low">Низкий</MenuItem>
              <MenuItem value="Medium">Средний</MenuItem>
              <MenuItem value="High">Высокий</MenuItem>
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense">
            <InputLabel>Проект</InputLabel>
            <Select
              value={newTask.project_id || ""}
              onChange={(e) =>
                setNewTask({
                  ...newTask,
                  project_id: e.target.value || null,
                })
              }
              label="Проект"
            >
              <MenuItem value="">Без проекта</MenuItem>
              {projects.map((project) => (
                <MenuItem key={project.id} value={project.id}>
                  {project.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense">
            <InputLabel>Теги</InputLabel>
            <Select
              multiple
              value={newTask.tag_ids}
              onChange={(e) =>
                setNewTask({
                  ...newTask,
                  tag_ids: e.target.value,
                })
              }
              label="Теги"
              renderValue={(selected) => {
                if (!selected || selected.length === 0) {
                  return "Не выбраны";
                }
                const selectedNames = selected
                  .map((id) => tags.find((tag) => tag.id === id)?.name)
                  .filter(Boolean);
                return selectedNames.join(", ");
              }}
            >
              {tags.map((tag) => (
                <MenuItem key={tag.id} value={tag.id}>
                  {tag.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenCreateDialog(false)}>Отмена</Button>
          <Button 
            onClick={handleCreateTask} 
            variant="contained" 
            color="primary"
            disabled={!newTask.title.trim()}
          >
            Создать
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default TaskList;