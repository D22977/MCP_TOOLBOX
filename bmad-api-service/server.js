require('dotenv').config();

const express = require('express');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs').promises;

const app = express();
// Allow PORT to be configured via environment variable, defaulting to 3000
const port = process.env.PORT || 3000;

app.use(express.json());

// --- Helper Functions ---

// Helper function to run a bmad-method command
const runBmadCommand = (command, args = []) => {
  return new Promise((resolve, reject) => {
    console.log(`Running command: npx bmad-method ${command} ${args.join(' ')}`);
    const bmadProcess = spawn('npx', ['bmad-method', command, ...args], {
      cwd: path.join(__dirname, 'bmad-project'), // Run inside the BMAD project directory
      stdio: ['pipe', 'pipe', 'pipe']
    });

    let stdout = '';
    let stderr = '';

    bmadProcess.stdout.on('data', (data) => {
      stdout += data.toString();
    });

    bmadProcess.stderr.on('data', (data) => {
      stderr += data.toString();
    });

    bmadProcess.on('close', (code) => {
      if (code === 0) {
        resolve({ stdout, stderr });
      } else {
        reject(new Error(`Command failed with exit code ${code}: ${stderr}`));
      }
    });

    bmadProcess.on('error', (error) => {
      reject(error);
    });
  });
};

// Helper function to run an MCP Toolbox Python script
const runMcpScript = (scriptName, args = [], envVars = {}) => {
  return new Promise((resolve, reject) => {
    // Define the path to the Python script
    const scriptPath = path.join(__dirname, 'mcp-scripts', scriptName);

    // Set up environment variables for the child process
    // Crucially, we pass the GOOGLE_API_KEY
    const env = { ...process.env, ...envVars };
    
    // Ensure MCP_Toolbox is in the Python path
    // Adjust the path as necessary for your setup
    const mcpToolboxPath = path.resolve(__dirname, '..', 'MCP_Toolbox'); 
    env.PYTHONPATH = `${mcpToolboxPath}${path.delimiter}${env.PYTHONPATH || ''}`;

    console.log(`Running MCP script: python ${scriptPath} ${args.join(' ')}`);
    console.log(`PYTHONPATH: ${env.PYTHONPATH}`);
    
    // Spawn the Python process
    const pythonProcess = spawn('python', [scriptPath, ...args], {
      env: env,
      stdio: ['pipe', 'pipe', 'pipe'] // stdin, stdout, stderr
    });

    let stdout = '';
    let stderr = '';

    pythonProcess.stdout.on('data', (data) => {
      stdout += data.toString();
    });

    pythonProcess.stderr.on('data', (data) => {
      stderr += data.toString();
    });

    pythonProcess.on('close', (code) => {
      if (code === 0) {
        resolve({ stdout, stderr });
      } else {
        reject(new Error(`MCP Script failed with exit code ${code}: ${stderr}`));
      }
    });

    pythonProcess.on('error', (error) => {
      reject(error);
    });
  });
};

// Ensure BMAD project directory exists
const ensureBmadProject = async () => {
  const projectDir = path.join(__dirname, 'bmad-project');
  try {
    await fs.access(projectDir);
  } catch (error) {
    // Directory doesn't exist, create it and initialize BMAD
    await fs.mkdir(projectDir, { recursive: true });
    try {
      // Try to run install command
      await runBmadCommand('install', [projectDir]);
    } catch (installError) {
      console.error('Failed to install BMAD in project directory:', installError);
      // If install command fails, we might need to copy files or handle differently
      // For now, we'll just log the error and continue
    }
  }
};

// Initialize BMAD project on server start
ensureBmadProject().catch(console.error);

// --- API Endpoints ---

// API endpoint to dispatch an agent
const { runBmadAgent } = require('./controllers/agentController');

app.post('/agents/dispatch', async (req, res) => {
  const { agentName, task, useLLM = false } = req.body;

  if (!agentName || !task) {
    return res.status(400).json({ error: 'Agent name and task are required' });
  }

  try {
    let result;
    
    if (useLLM) {
      // --- Integration with MCP Toolbox LLM ---
      console.log(`Dispatching agent '${agentName}' with LLM for task: ${task}`);
      
      // For demonstration, we assume the task is a query string for the LLM.
      // In a more complex scenario, you might need to structure the task differently.
      const mcpArgs = [task]; 
      
      // Get the GOOGLE_API_KEY from environment variables or request body (less secure)
      // It's better to rely on the server's environment.
      const googleApiKey = process.env.GOOGLE_API_KEY;
      if (!googleApiKey) {
         return res.status(500).json({ error: 'GOOGLE_API_KEY is not configured on the server.' });
      }
      
      const envVars = { 
        GOOGLE_API_KEY: googleApiKey,
        // Add this line for MCPProxy compatibility in Python scripts
        MCP_API_KEY_GOOGLE_GEMINI: googleApiKey 
      };
      
      try {
        const mcpResult = await runMcpScript('llm_query_executor.py', mcpArgs, envVars);
        result = {
          agent: agentName,
          task: task,
          status: 'completed_with_llm',
          result: mcpResult.stdout.trim(), // Use the output from the Python script
          timestamp: new Date().toISOString()
        };
      } catch (mcpError) {
        console.error('Error calling MCP Toolbox LLM:', mcpError);
        return res.status(500).json({ error: 'Failed to execute task with LLM', details: mcpError.message });
      }
      
    } else {
      // --- Standard (non-LLM) Agent Dispatch using the new controller ---
      console.log(`Dispatching agent '${agentName}' for task: ${task}`);
      
      try {
        // Call the controller function to run the BMAD agent
        result = await runBmadAgent(agentName, task);
        // Ensure the result has a status field for consistency
        result.status = result.status || 'completed';
      } catch (agentError) {
        console.error('Error running BMAD agent:', agentError);
        return res.status(500).json({ error: 'Failed to run BMAD agent', details: agentError.message });
      }
    }
    
    res.json(result);
  } catch (error) {
    console.error('Error dispatching agent:', error);
    // More robust error handling to avoid circular JSON error
    const errorMessage = error.message || 'Unknown error occurred';
    res.status(500).json({ error: 'Failed to dispatch agent', details: errorMessage });
  }
});


// API endpoint to flatten codebase
app.post('/codebase/flatten', async (req, res) => {
  const { inputDir, outputFile } = req.body;

  if (!inputDir || !outputFile) {
    return res.status(400).json({ error: 'Input directory and output file are required' });
  }

  try {
    // Run the flatten command
    const result = await runBmadCommand('flatten', ['-i', inputDir, '-o', outputFile]);
    res.json({ 
      message: 'Codebase flattened successfully',
      inputDir: inputDir,
      outputFile: outputFile,
      details: result
    });
  } catch (error) {
    console.error('Error flattening codebase:', error);
    res.status(500).json({ error: 'Failed to flatten codebase', details: error.message });
  }
});

// API endpoint to get status
app.get('/status', (req, res) => {
  res.json({ 
    service: 'BMAD API Service',
    status: 'running',
    timestamp: new Date().toISOString()
  });
});

app.listen(port, () => {
  console.log(`BMAD API Service listening at http://localhost:${port}`);
});